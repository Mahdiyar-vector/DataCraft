
from datacraft.core.loader import load_dataset
from datacraft.core.profiler import profile_dataset
from datacraft.core.validator import validate_dataset
from datacraft.core.cleaner import clean_dataset
from datacraft.core.exporter import save_dataset
from datacraft.core.reporter import save_json_report


INPUT_FILE = "data/samples/customers.csv"
OUTPUT_FILE = "output/customers_cleaned.csv"
REPORT_FILE = "reports/customers_report.json"


VALIDATION_RULES = {
    "required_columns": ["name", "email", "age"],
    "columns": {
        "name": {
            "not_null": True,
            "type": "string"
        },
        "email": {
            "not_null": True,
            "unique": True,
            "format": "email"
        },
        "age": {
            "not_null": True,
            "type": "integer",
            "min": 0,
            "max": 120
        }
    }
}


def main():
    try:
        print("\n========== DATACRAFT ==========")

        # Load dataset
        df = load_dataset(INPUT_FILE)

        print("\n========== DATASET LOADED ==========")
        print(df.head())

        # Profile dataset
        profile = profile_dataset(df)

        print("\n========== DATASET OVERVIEW ==========")

        for key, value in profile["overview"].items():
            print(f"{key}: {value}")

        # Validate original dataset
        validation = validate_dataset(
            df,
            VALIDATION_RULES
        )

        print("\n========== VALIDATION REPORT ==========")
        print(f"Valid dataset: {validation['is_valid']}")
        print(f"Total issues: {validation['total_issues']}")

        for issue in validation["issues"]:
            print(f"\nColumn: {issue['column']}")
            print(f"Rule: {issue['rule']}")
            print(f"Invalid values: {issue['invalid_count']}")
            print(f"Rows: {issue['row_indices']}")
            print(f"Message: {issue['message']}")

        # Clean dataset
        cleaned_df, cleaning_report = clean_dataset(
            df,
            trim_strings=True,
            remove_duplicate_rows=True,
            missing_strategy="drop"
        )

        print("\n========== CLEANING REPORT ==========")
        print(f"Rows before: {cleaning_report['rows_before']}")
        print(f"Rows after: {cleaning_report['rows_after']}")
        print(
            f"Missing values before: "
            f"{cleaning_report['missing_before']}"
        )
        print(
            f"Missing values after: "
            f"{cleaning_report['missing_after']}"
        )

        print("\nCleaning steps:")

        for step in cleaning_report["steps"]:
            print(step)

        # Validate cleaned dataset
        final_validation = validate_dataset(
            cleaned_df,
            VALIDATION_RULES
        )

        print("\n========== FINAL VALIDATION ==========")
        print(f"Valid dataset: {final_validation['is_valid']}")
        print(f"Total issues: {final_validation['total_issues']}")

        for issue in final_validation["issues"]:
            print(f"\nColumn: {issue['column']}")
            print(f"Rule: {issue['rule']}")
            print(f"Invalid values: {issue['invalid_count']}")
            print(f"Rows: {issue['row_indices']}")
            print(f"Message: {issue['message']}")

        # Export cleaned dataset
        export_report = save_dataset(
            cleaned_df,
            OUTPUT_FILE
        )

        print("\n========== EXPORT REPORT ==========")
        print(f"File: {export_report['file_path']}")
        print(f"Format: {export_report['format']}")
        print(f"Rows saved: {export_report['rows_saved']}")
        print(f"Columns saved: {export_report['columns_saved']}")

        # Build comprehensive report
        complete_report = {
            "project": "DataCraft",
            "input_file": INPUT_FILE,
            "output_file": OUTPUT_FILE,
            "dataset_profile": profile,
            "initial_validation": validation,
            "cleaning_report": cleaning_report,
            "final_validation": final_validation,
            "export_report": export_report
        }

        # Save JSON report
        report_result = save_json_report(
            complete_report,
            REPORT_FILE
        )

        print("\n========== REPORTING ENGINE ==========")
        print(f"Report file: {report_result['file_path']}")
        print(f"Format: {report_result['format']}")
        print(f"Status: {report_result['status']}")

        print("\n========== DATACRAFT COMPLETED ==========")

    except Exception as error:
        print(f"\nError: {error}")


if __name__ == "__main__":
    main()
