
import logging
from pathlib import Path

from datacraft.core.loader import load_dataset
from datacraft.core.profiler import profile_dataset
from datacraft.core.validator import validate_dataset
from datacraft.core.cleaner import clean_dataset
from datacraft.core.exporter import save_dataset
from datacraft.core.reporter import save_json_report
from datacraft.core.logger import setup_logger
from datacraft.core.config_manager import load_config


# Project configuration
PROJECT_ROOT = Path(__file__).resolve().parent
CONFIG_FILE = PROJECT_ROOT / "config" / "settings.json"


def get_project_settings():
    config = load_config(CONFIG_FILE)

    paths = {
        key: PROJECT_ROOT / value
        for key, value in config["paths"].items()
    }

    return config, paths


def main():
    logger = None

    try:
        # Load configuration
        config, paths = get_project_settings()

        log_level = getattr(
            logging,
            config["logging"]["level"].upper()
        )

        logger = setup_logger(
            log_file=str(paths["log_file"]),
            level=log_level
        )

        logger.info("DataCraft started")
        logger.info("Configuration loaded successfully")

        # Extract configuration
        input_file = paths["input_file"]
        output_file = paths["output_file"]
        report_file = paths["report_file"]

        validation_rules = config["validation"]
        cleaning_settings = config["cleaning"]

        print("\n========== DATACRAFT ==========")

        # Load dataset
        df = load_dataset(input_file)

        logger.info(
            "Dataset loaded successfully: %s",
            input_file
        )

        print("\n========== DATASET LOADED ==========")
        print(df.head())

        # Profile dataset
        profile = profile_dataset(df)

        logger.info("Dataset profiling completed")

        print("\n========== DATASET OVERVIEW ==========")

        for key, value in profile["overview"].items():
            print(f"{key}: {value}")

        # Validate original dataset
        validation = validate_dataset(
            df,
            validation_rules
        )

        logger.info(
            "Initial validation completed: %s issues found",
            validation["total_issues"]
        )

        if not validation["is_valid"]:
            logger.warning(
                "Initial dataset validation failed"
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
            trim_strings=cleaning_settings["trim_strings"],
            remove_duplicate_rows=cleaning_settings[
                "remove_duplicate_rows"
            ],
            missing_strategy=cleaning_settings["missing_strategy"]
        )

        logger.info(
            "Dataset cleaning completed: %s rows remaining",
            cleaning_report["rows_after"]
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
            validation_rules
        )

        logger.info(
            "Final validation completed: %s issues found",
            final_validation["total_issues"]
        )

        if not final_validation["is_valid"]:
            logger.warning(
                "Cleaned dataset still contains validation issues"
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
            str(output_file)
        )

        logger.info(
            "Cleaned dataset exported successfully: %s",
            export_report["file_path"]
        )

        print("\n========== EXPORT REPORT ==========")
        print(f"File: {export_report['file_path']}")
        print(f"Format: {export_report['format']}")
        print(f"Rows saved: {export_report['rows_saved']}")
        print(f"Columns saved: {export_report['columns_saved']}")

        # Build comprehensive report
        complete_report = {
            "project": config["project"]["name"],
            "version": config["project"]["version"],
            "input_file": str(input_file),
            "output_file": str(output_file),
            "dataset_profile": profile,
            "initial_validation": validation,
            "cleaning_report": cleaning_report,
            "final_validation": final_validation,
            "export_report": export_report
        }

        # Save JSON report
        report_result = save_json_report(
            complete_report,
            str(report_file)
        )

        logger.info(
            "JSON report saved successfully: %s",
            report_result["file_path"]
        )

        print("\n========== REPORTING ENGINE ==========")
        print(f"Report file: {report_result['file_path']}")
        print(f"Format: {report_result['format']}")
        print(f"Status: {report_result['status']}")

        logger.info("DataCraft completed successfully")

        print("\n========== DATACRAFT COMPLETED ==========")

    except Exception as error:
        if logger is not None:
            logger.exception("DataCraft execution failed")

        print(f"\nError: {error}")


if __name__ == "__main__":
    main()
