
from io import BytesIO
from datetime import datetime
from pathlib import Path
from functools import wraps
import json
import uuid
import os

import pandas as pd

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session,
    send_file,
    jsonify
)

from werkzeug.utils import secure_filename

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


# =====================================================
# CONFIGURATION
# =====================================================

BASE_DIR = Path(__file__).resolve().parent

UPLOAD_FOLDER = BASE_DIR / "uploads"
EXPORT_FOLDER = BASE_DIR / "exports"

UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
EXPORT_FOLDER.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {"csv", "xlsx", "json"}

MAX_FILE_SIZE = 50 * 1024 * 1024

app = Flask(__name__)

app.secret_key = os.environ.get(
    "CLEANX_SECRET_KEY",
    "cleanx-development-secret-change-this"
)

app.config["MAX_CONTENT_LENGTH"] = MAX_FILE_SIZE

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"


# =====================================================
# FILE VALIDATION
# =====================================================

def allowed_file(filename):

    return (
        bool(filename)
        and "." in filename
        and filename.rsplit(".", 1)[1].lower()
        in ALLOWED_EXTENSIONS
    )


# =====================================================
# DATASET READER
# =====================================================

def read_dataset(file_path):

    file_path = Path(file_path)

    extension = file_path.suffix.lower()

    if extension == ".csv":

        encodings = [
            "utf-8-sig",
            "utf-8",
            "cp1252",
            "latin1"
        ]

        last_error = None

        for encoding in encodings:

            try:

                return pd.read_csv(
                    file_path,
                    encoding=encoding
                )

            except UnicodeDecodeError as error:

                last_error = error

        raise ValueError(
            f"Unable to decode CSV file: {last_error}"
        )

    elif extension == ".xlsx":

        return pd.read_excel(
            file_path,
            engine="openpyxl"
        )

    elif extension == ".json":

        with open(
            file_path,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

        if isinstance(data, list):

            return pd.json_normalize(data)

        elif isinstance(data, dict):

            return pd.json_normalize(data)

        raise ValueError(
            "Unsupported JSON structure. Expected an object or list."
        )

    raise ValueError("Unsupported file format.")


# =====================================================
# DATASET STORAGE
# =====================================================

def get_dataset_paths():

    dataset_id = session.get("dataset_id")

    if not dataset_id:

        raise ValueError(
            "Please upload a dataset first."
        )

    if Path(dataset_id).name != dataset_id:

        raise ValueError(
            "Invalid dataset reference."
        )

    original_path = UPLOAD_FOLDER / dataset_id

    working_path = EXPORT_FOLDER / f"{dataset_id}.csv"

    history_path = EXPORT_FOLDER / f"{dataset_id}_history.json"

    if not original_path.is_file():

        raise ValueError(
            "Original dataset not found."
        )

    return original_path, working_path, history_path


def get_working_dataset():

    original_path, working_path, _ = get_dataset_paths()

    if working_path.exists():

        return pd.read_csv(
            working_path
        )

    return read_dataset(original_path)


def save_working_dataset(df):

    _, working_path, _ = get_dataset_paths()

    df.to_csv(
        working_path,
        index=False,
        encoding="utf-8-sig"
    )


# =====================================================
# CLEANING ACTIVITY HISTORY
# =====================================================

def save_activity(action, details):

    try:

        _, _, history_path = get_dataset_paths()

        history = []

        if history_path.exists():

            with open(
                history_path,
                "r",
                encoding="utf-8"
            ) as file:

                history = json.load(file)

        history.append({

            "action": action,

            "details": details,

            "timestamp": datetime.now().strftime(
                "%d-%m-%Y %H:%M:%S"
            )

        })

        with open(
            history_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                history,
                file,
                indent=4
            )

    except Exception:

        app.logger.exception(
            "Unable to save cleaning activity."
        )


def get_activity():

    try:

        _, _, history_path = get_dataset_paths()

        if history_path.exists():

            with open(
                history_path,
                "r",
                encoding="utf-8"
            ) as file:

                return json.load(file)

    except Exception:

        pass

    return []


# =====================================================
# DATASET ANALYSIS
# =====================================================

def analyse_dataset(df):

    return {

        "total_rows": int(len(df)),

        "total_columns": int(len(df.columns)),

        "missing_values": int(
            df.isnull().sum().sum()
        ),

        "duplicate_rows": int(
            df.duplicated().sum()
        ),

        "memory_usage": round(
            df.memory_usage(deep=True).sum() / 1024,
            2
        )

    }


# =====================================================
# DATASET COMPARISON
# =====================================================

def compare_datasets(original, cleaned):

    original_stats = analyse_dataset(original)

    cleaned_stats = analyse_dataset(cleaned)

    original_columns = list(original.columns)

    cleaned_columns = list(cleaned.columns)

    added_columns = [
        column
        for column in cleaned_columns
        if column not in original_columns
    ]

    removed_columns = [
        column
        for column in original_columns
        if column not in cleaned_columns
    ]

    return {

        "original_rows": original_stats["total_rows"],

        "cleaned_rows": cleaned_stats["total_rows"],

        "original_columns": original_stats["total_columns"],

        "cleaned_columns": cleaned_stats["total_columns"],

        "original_missing": original_stats["missing_values"],

        "cleaned_missing": cleaned_stats["missing_values"],

        "original_duplicates": original_stats["duplicate_rows"],

        "cleaned_duplicates": cleaned_stats["duplicate_rows"],

        "rows_removed": (
            original_stats["total_rows"]
            - cleaned_stats["total_rows"]
        ),

        "added_columns": added_columns,

        "removed_columns": removed_columns,

        "missing_values_resolved": (
            original_stats["missing_values"]
            - cleaned_stats["missing_values"]
        )

    }


# =====================================================
# DASHBOARD RENDERER
# =====================================================

def render_dashboard():

    uploaded = False

    analysis = None

    preview = []

    columns = []

    filename = None

    comparison = None

    activity = []

    if session.get("dataset_id"):

        try:

            df = get_working_dataset()

            original_path, _, _ = get_dataset_paths()

            original_df = read_dataset(
                original_path
            )

            comparison = compare_datasets(
                original_df,
                df
            )

            uploaded = True

            filename = session.get(
                "original_filename"
            )

            analysis = analyse_dataset(df)

            columns = list(df.columns)

            preview = df.head(10).fillna("").to_dict(
                orient="records"
            )

            activity = get_activity()

        except Exception as error:

            app.logger.exception(
                "Dashboard rendering failed."
            )

            flash(str(error))

    return render_template(
        "index.html",
        uploaded=uploaded,
        filename=filename,
        analysis=analysis,
        preview=preview,
        preview_columns=columns,
        comparison=comparison,
        activity=activity
    )


# =====================================================
# HOME
# =====================================================

@app.route("/")
def home():

    return render_dashboard()


# =====================================================
# FILE UPLOAD
# =====================================================

@app.route("/upload", methods=["POST"])
def upload_file():

    if "dataset" not in request.files:

        flash("No file selected.")

        return redirect(url_for("home"))

    file = request.files["dataset"]

    if not file.filename:

        flash("Please select a dataset.")

        return redirect(url_for("home"))

    if not allowed_file(file.filename):

        flash(
            "Only CSV, XLSX and JSON files are supported."
        )

        return redirect(url_for("home"))

    original_name = secure_filename(
        file.filename
    )

    if not original_name:

        flash("Invalid filename.")

        return redirect(url_for("home"))

    extension = Path(original_name).suffix.lower()

    unique_name = (
        f"{uuid.uuid4().hex}{extension}"
    )

    file_path = UPLOAD_FOLDER / unique_name

    try:

        file.save(file_path)

        if file_path.stat().st_size == 0:

            raise ValueError(
                "Uploaded file is empty."
            )

        df = read_dataset(file_path)

        if df.empty or len(df.columns) == 0:

            raise ValueError(
                "Dataset contains no usable records."
            )

        # Reset previous dataset history.

        session["dataset_id"] = unique_name

        session["original_filename"] = original_name

        flash(
            "Dataset uploaded successfully!"
        )

        return redirect(url_for("home"))

    except Exception as error:

        if file_path.exists():

            file_path.unlink()

        app.logger.exception(
            "Dataset upload failed."
        )

        flash(
            f"Upload failed: {error}"
        )

        return redirect(url_for("home"))


# =====================================================
# CLEANING OPERATIONS
# =====================================================

@app.route("/clean", methods=["POST"])
def clean_dataset():

    try:

        df = get_working_dataset()

        action = request.form.get("action")

        before_rows = len(df)

        # ---------------------------------------------
        # REMOVE DUPLICATES
        # ---------------------------------------------

        if action == "remove_duplicates":

            df = df.drop_duplicates()

            removed = before_rows - len(df)

            message = (
                f"{removed} duplicate rows removed."
            )

        # ---------------------------------------------
        # DROP MISSING ROWS
        # ---------------------------------------------

        elif action == "drop_missing":

            df = df.dropna()

            removed = before_rows - len(df)

            message = (
                f"{removed} rows with missing values removed."
            )

        # ---------------------------------------------
        # FILL MISSING VALUES
        # ---------------------------------------------

        elif action == "fill_missing":

            column = request.form.get("column")

            strategy = request.form.get("strategy")

            if column not in df.columns:

                raise ValueError(
                    "Invalid column selected."
                )

            if strategy == "mean":

                if not pd.api.types.is_numeric_dtype(
                    df[column]
                ):

                    raise ValueError(
                        "Mean requires a numeric column."
                    )

                value = df[column].mean()

            elif strategy == "median":

                if not pd.api.types.is_numeric_dtype(
                    df[column]
                ):

                    raise ValueError(
                        "Median requires a numeric column."
                    )

                value = df[column].median()

            elif strategy == "mode":

                modes = df[column].mode(
                    dropna=True
                )

                if modes.empty:

                    raise ValueError(
                        "No value available for mode."
                    )

                value = modes.iloc[0]

            elif strategy == "constant":

                value = request.form.get(
                    "constant_value",
                    "Unknown"
                )

            else:

                raise ValueError(
                    "Invalid filling strategy."
                )

            df[column] = df[column].fillna(value)

            message = (
                f"Missing values handled in {column}."
            )

        # ---------------------------------------------
        # TRIM WHITESPACE
        # ---------------------------------------------

        elif action == "trim_whitespace":

            for column in df.select_dtypes(
                include=["object", "string"]
            ).columns:

                df[column] = df[column].apply(
                    lambda value: value.strip()
                    if isinstance(value, str)
                    else value
                )

            message = (
                "Whitespace removed from text columns."
            )

        # ---------------------------------------------
        # DROP COLUMN
        # ---------------------------------------------

        elif action == "drop_column":

            column = request.form.get("column")

            if column not in df.columns:

                raise ValueError(
                    "Invalid column."
                )

            if len(df.columns) <= 1:

                raise ValueError(
                    "Cannot delete the last column."
                )

            df = df.drop(
                columns=[column]
            )

            message = (
                f"Column {column} deleted."
            )

        # ---------------------------------------------
        # RENAME COLUMN
        # ---------------------------------------------

        elif action == "rename_column":

            column = request.form.get("column")

            new_name = request.form.get(
                "new_name",
                ""
            ).strip()

            if column not in df.columns:

                raise ValueError(
                    "Invalid column."
                )

            if not new_name:

                raise ValueError(
                    "New column name is required."
                )

            if new_name in df.columns and new_name != column:

                raise ValueError(
                    "Column name already exists."
                )

            df = df.rename(
                columns={
                    column: new_name
                }
            )

            message = (
                f"Column renamed to {new_name}."
            )

        # ---------------------------------------------
        # FIND AND REPLACE
        # ---------------------------------------------

        elif action == "replace_values":

            column = request.form.get("column")

            old_value = request.form.get(
                "old_value",
                ""
            )

            new_value = request.form.get(
                "new_value",
                ""
            )

            if column not in df.columns:

                raise ValueError(
                    "Invalid column."
                )

            df[column] = df[column].replace(
                old_value,
                new_value
            )

            message = (
                f"Values replaced in {column}."
            )

        # ---------------------------------------------
        # DATA TYPE CONVERSION
        # ---------------------------------------------

        elif action == "convert_dtype":

            column = request.form.get("column")

            dtype = request.form.get("dtype")

            if column not in df.columns:

                raise ValueError(
                    "Invalid column."
                )

            if dtype == "numeric":

                df[column] = pd.to_numeric(
                    df[column],
                    errors="coerce"
                )

            elif dtype == "string":

                df[column] = df[column].astype(
                    "string"
                )

            elif dtype == "datetime":

                df[column] = pd.to_datetime(
                    df[column],
                    errors="coerce"
                )

            else:

                raise ValueError(
                    "Invalid data type."
                )

            message = (
                f"Data type converted for {column}."
            )

        else:

            raise ValueError(
                "Unknown cleaning operation."
            )

        # Save updated dataset.

        save_working_dataset(df)

        save_activity(
            action,
            message
        )

        flash(message)

    except Exception as error:

        app.logger.exception(
            "Cleaning operation failed."
        )

        flash(
            f"Cleaning error: {error}"
        )

    return redirect(url_for("home"))


# =====================================================
# RESET DATASET
# =====================================================

@app.route("/reset", methods=["POST"])
def reset_dataset():

    try:

        _, working_path, history_path = get_dataset_paths()

        if working_path.exists():

            working_path.unlink()

        if history_path.exists():

            history_path.unlink()

        flash(
            "Dataset restored to its original state."
        )

    except Exception as error:

        flash(str(error))

    return redirect(url_for("home"))


# =====================================================
# EXPORT CSV
# =====================================================

@app.route("/export/csv")
def export_csv():

    try:

        df = get_working_dataset()

        output = BytesIO()

        output.write(
            df.to_csv(
                index=False
            ).encode("utf-8-sig")
        )

        output.seek(0)

        return send_file(
            output,
            as_attachment=True,
            download_name="CleanX_Cleaned_Dataset.csv",
            mimetype="text/csv"
        )

    except Exception as error:

        flash(str(error))

        return redirect(url_for("home"))


# =====================================================
# EXPORT EXCEL
# =====================================================

@app.route("/export/excel")
def export_excel():

    try:

        df = get_working_dataset()

        output = BytesIO()

        with pd.ExcelWriter(
            output,
            engine="openpyxl"
        ) as writer:

            df.to_excel(
                writer,
                index=False,
                sheet_name="Cleaned Data"
            )

        output.seek(0)

        return send_file(
            output,
            as_attachment=True,
            download_name="CleanX_Cleaned_Dataset.xlsx",
            mimetype=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            )
        )

    except Exception as error:

        flash(str(error))

        return redirect(url_for("home"))


# =====================================================
# EXPORT PDF REPORT
# =====================================================

@app.route("/export/report")
def export_report():

    try:

        original_path, _, _ = get_dataset_paths()

        original_df = read_dataset(
            original_path
        )

        df = get_working_dataset()

        comparison = compare_datasets(
            original_df,
            df
        )

        output = BytesIO()

        pdf = canvas.Canvas(
            output,
            pagesize=A4
        )

        width, height = A4

        def draw_header():

            pdf.setFont(
                "Helvetica-Bold",
                20
            )

            pdf.drawString(
                50,
                height - 55,
                "CleanX Data Cleaning Report"
            )

            pdf.setFont(
                "Helvetica",
                9
            )

            pdf.drawString(
                50,
                height - 75,
                f"Generated: {datetime.now().strftime('%d-%m-%Y %H:%M')}"
            )

            pdf.line(
                50,
                height - 90,
                width - 50,
                height - 90
            )

        draw_header()

        y = height - 125

        def draw_section(title):

            nonlocal y

            if y < 100:

                pdf.showPage()

                draw_header()

                y = height - 125

            pdf.setFont(
                "Helvetica-Bold",
                13
            )

            pdf.drawString(
                50,
                y,
                title
            )

            y -= 25

        def draw_line(text):

            nonlocal y

            if y < 70:

                pdf.showPage()

                draw_header()

                y = height - 125

            pdf.setFont(
                "Helvetica",
                10
            )

            pdf.drawString(
                60,
                y,
                str(text)[:100]
            )

            y -= 20

        # Dataset information

        draw_section(
            "Dataset Information"
        )

        draw_line(
            f"Original filename: {session.get('original_filename', 'Dataset')}"
        )

        draw_line(
            f"Total rows: {comparison['original_rows']}"
        )

        draw_line(
            f"Total columns: {comparison['original_columns']}"
        )

        # Comparison

        draw_section(
            "Original vs Cleaned Dataset"
        )

        report_lines = [

            f"Original rows: {comparison['original_rows']}",

            f"Cleaned rows: {comparison['cleaned_rows']}",

            f"Rows removed: {comparison['rows_removed']}",

            f"Original columns: {comparison['original_columns']}",

            f"Cleaned columns: {comparison['cleaned_columns']}",

            f"Original missing values: {comparison['original_missing']}",

            f"Remaining missing values: {comparison['cleaned_missing']}",

            f"Missing values resolved: {comparison['missing_values_resolved']}",

            f"Original duplicate rows: {comparison['original_duplicates']}",

            f"Remaining duplicate rows: {comparison['cleaned_duplicates']}"

        ]

        for line in report_lines:

            draw_line(line)

        # Column changes

        draw_section(
            "Column Changes"
        )

        draw_line(
            f"Added columns: {', '.join(map(str, comparison['added_columns'])) or 'None'}"
        )

        draw_line(
            f"Removed columns: {', '.join(map(str, comparison['removed_columns'])) or 'None'}"
        )

        # Activity

        draw_section(
            "Cleaning Activity"
        )

        activities = get_activity()

        if activities:

            for item in activities:

                draw_line(
                    f"{item.get('timestamp', '')} - {item.get('details', '')}"
                )

        else:

            draw_line(
                "No cleaning operations recorded."
            )

        # Footer

        pdf.setFont(
            "Helvetica-Bold",
            10
        )

        pdf.drawString(
            50,
            35,
            "CleanX - Data Quality Analysis Platform"
        )

        pdf.save()

        output.seek(0)

        return send_file(
            output,
            as_attachment=True,
            download_name="CleanX_Cleaning_Report.pdf",
            mimetype="application/pdf"
        )

    except Exception as error:

        app.logger.exception(
            "PDF report generation failed."
        )

        flash(
            f"Report generation failed: {error}"
        )

        return redirect(url_for("home"))


# =====================================================
# ACTIVITY API
# =====================================================

@app.route("/api/activity")
def activity_api():

    try:

        return jsonify({

            "status": "success",

            "activity": get_activity()

        })

    except Exception as error:

        return jsonify({

            "status": "error",

            "message": str(error)

        }), 400


# =====================================================
# DATASET ANALYSIS API
# =====================================================

@app.route("/api/analysis")
def analysis_api():

    try:

        df = get_working_dataset()

        original_path, _, _ = get_dataset_paths()

        original_df = read_dataset(
            original_path
        )

        return jsonify({

            "status": "success",

            "analysis": analyse_dataset(df),

            "comparison": compare_datasets(
                original_df,
                df
            )

        })

    except Exception as error:

        return jsonify({

            "status": "error",

            "message": str(error)

        }), 400


# =====================================================
# HEALTH CHECK
# =====================================================

@app.route("/health")
def health():

    return jsonify({

        "application": "CleanX",

        "status": "online",

        "timestamp": datetime.now().isoformat()

    })


# =====================================================
# ERROR HANDLING
# =====================================================

@app.errorhandler(413)
def file_too_large(error):

    flash(
        "Maximum upload size is 50 MB."
    )

    return redirect(
        url_for("home")
    )


@app.errorhandler(404)
def page_not_found(error):

    return jsonify({

        "error": "Page not found",

        "status": 404

    }), 404


@app.errorhandler(500)
def internal_server_error(error):

    app.logger.exception(
        "Internal server error."
    )

    return jsonify({

        "error": "Internal server error",

        "status": 500

    }), 500


# =====================================================
# APPLICATION START
# =====================================================

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )