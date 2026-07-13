from flask import Flask, render_template, request, redirect, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.utils import secure_filename
import os
import pandas as pd
import plotly.express as px
import plotly.io as pio

app = Flask(__name__)
app.secret_key = 'data_dashboard_secret_key'

DB_PASSWORD = os.environ.get('DB_PASSWORD')

app.config['SQLALCHEMY_DATABASE_URI'] = f'mysql+pymysql://avnadmin:{DB_PASSWORD}@mysql-ec21fae-riyaraiips-16b4.e.aivencloud.com:25122/defaultdb'
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    'connect_args': {
        'ssl': {'ssl': True}
    }
}

db = SQLAlchemy(app)

app.config['UPLOAD_FOLDER'] = 'uploads'
if not os.path.exists('uploads'):
    os.makedirs('uploads')

ALLOWED_EXTENSIONS = {'csv'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


class Dataset(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(200), nullable=False)
    upload_date = db.Column(db.DateTime, default=datetime.utcnow)

    total_rows = db.Column(db.Integer)
    total_columns = db.Column(db.Integer)

    missing_values_before = db.Column(db.Integer)
    missing_values_after = db.Column(db.Integer)
    duplicates_removed = db.Column(db.Integer)

    file_path = db.Column(db.String(300))

    def __repr__(self):
        return f"<Dataset {self.filename}>"


@app.route('/')
def home():
    return "Data Dashboard app is running!"


@app.route('/upload-form')
def upload_form():
    return render_template('upload.html')


@app.route('/upload', methods=['POST'])
def upload_file():
    try:
        if 'csv_file' not in request.files:
            flash('No file uploaded!')
            return redirect('/upload-form')

        file = request.files['csv_file']

        if file.filename == '':
            flash('No file selected!')
            return redirect('/upload-form')

        if not allowed_file(file.filename):
            flash('Only CSV files are allowed!')
            return redirect('/upload-form')

        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        try:
            df = pd.read_csv(filepath)
        except Exception:
            flash('Invalid or corrupted CSV file!')
            if os.path.exists(filepath):
                os.remove(filepath)
            return redirect('/upload-form')

        # Remove unwanted "Unnamed" columns
        df = df.loc[:, ~df.columns.str.contains('^Unnamed')]

        total_rows_before = len(df)
        missing_before = df.isnull().sum().sum()

        # Remove duplicate rows
        df_cleaned = df.drop_duplicates()
        duplicates_removed = total_rows_before - len(df_cleaned)

        # Remove rows with missing values
        df_cleaned = df_cleaned.dropna()
        missing_after = df_cleaned.isnull().sum().sum()

        cleaned_path = os.path.join(
            app.config['UPLOAD_FOLDER'],
            f"cleaned_{filename}"
        )
        df_cleaned.to_csv(cleaned_path, index=False)

        new_dataset = Dataset(
            filename=filename,
            total_rows=len(df_cleaned),
            total_columns=len(df_cleaned.columns),
            missing_values_before=int(missing_before),
            missing_values_after=int(missing_after),
            duplicates_removed=int(duplicates_removed),
            file_path=cleaned_path
        )

        db.session.add(new_dataset)
        db.session.commit()

        flash(
            f'{filename} uploaded and cleaned successfully! '
            f'Removed {duplicates_removed} duplicates, '
            f'found {missing_before} missing values.'
        )

    except Exception as e:
        db.session.rollback()
        flash(f'ERROR: {str(e)}')

    return redirect('/upload-form')
@app.route('/dashboard')
def dashboard():
    latest_dataset = Dataset.query.order_by(Dataset.upload_date.desc()).first()

    graphs = []
    preview_data = None

    if latest_dataset:
        df = pd.read_csv(latest_dataset.file_path)

        preview_data = df.head(10).to_html(classes='table', index=False)

        numeric_cols = df.select_dtypes(include='number').columns

        for col in numeric_cols:
            fig = px.histogram(
                df,
                x=col,
                title=f'Distribution of {col}'
            )
            graphs.append(
                pio.to_html(fig, full_html=False)
            )

    return render_template(
        'dashboard.html',
        dataset=latest_dataset,
        graphs=graphs,
        preview=preview_data
    )


@app.route('/dashboard/<int:dataset_id>')
def dashboard_by_id(dataset_id):
    selected_dataset = Dataset.query.get(dataset_id)

    graphs = []
    preview_data = None

    if selected_dataset:
        df = pd.read_csv(selected_dataset.file_path)

        preview_data = df.head(10).to_html(
            classes='table',
            index=False
        )

        numeric_cols = df.select_dtypes(include='number').columns

        for col in numeric_cols:
            fig = px.histogram(
                df,
                x=col,
                title=f'Distribution of {col}'
            )

            graphs.append(
                pio.to_html(fig, full_html=False)
            )

    return render_template(
        'dashboard.html',
        dataset=selected_dataset,
        graphs=graphs,
        preview=preview_data
    )


@app.route('/history')
def history():
    all_datasets = Dataset.query.order_by(
        Dataset.upload_date.desc()
    ).all()

    return render_template(
        'history.html',
        datasets=all_datasets
    )


@app.route('/delete/<int:dataset_id>')
def delete_dataset(dataset_id):
    selected_dataset = Dataset.query.get(dataset_id)

    if selected_dataset:

        # Delete cleaned file
        if os.path.exists(selected_dataset.file_path):
            os.remove(selected_dataset.file_path)

        db.session.delete(selected_dataset)
        db.session.commit()

        flash(f"{selected_dataset.filename}'s record deleted!")

    else:
        flash("Dataset not found!")

    return redirect('/history')


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(
        host='0.0.0.0',
        port=port
    )