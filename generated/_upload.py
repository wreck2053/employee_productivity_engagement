import os
import glob
import pandas as pd
import snowflake.connector
from snowflake.connector.pandas_tools import write_pandas
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Snowflake credentials
SNOWFLAKE_USER = "WRECK2053"
SNOWFLAKE_PASSWORD = "Somerville4578"
SNOWFLAKE_ACCOUNT = "GPITJYU-XZ28090"
SNOWFLAKE_DATABASE = "SNOWFLAKE_LEARNING_DB"
SNOWFLAKE_SCHEMA = "EMPLOYEE_PRODUCTIVITY_ENGAGEMENT"
SNOWFLAKE_WAREHOUSE = "SNOWFLAKE_LEARNING_WH"


def get_csv_files():
    """Get all CSV files in the same directory as the script"""
    script_dir = Path(__file__).parent
    csv_files = glob.glob(str(script_dir / "*.csv"))
    logger.info(
        f"Found {len(csv_files)} CSV files: {[os.path.basename(f) for f in csv_files]}"
    )
    return csv_files


def create_snowflake_connection():
    """Create and return a Snowflake connection"""
    try:
        conn = snowflake.connector.connect(
            user=SNOWFLAKE_USER,
            password=SNOWFLAKE_PASSWORD,
            account=SNOWFLAKE_ACCOUNT,
            database=SNOWFLAKE_DATABASE,
            schema=SNOWFLAKE_SCHEMA,
            warehouse=SNOWFLAKE_WAREHOUSE,
        )
        logger.info("Successfully connected to Snowflake")
        return conn
    except Exception as e:
        logger.error(f"Failed to connect to Snowflake: {e}")
        raise


def sanitize_table_name(filename):
    """Convert filename to a valid Snowflake table name"""
    # Remove file extension and convert to uppercase
    table_name = os.path.splitext(filename)[0].upper()
    # Replace invalid characters with underscores
    table_name = "".join(c if c.isalnum() else "_" for c in table_name)
    # Ensure it starts with a letter or underscore
    if table_name and not (table_name[0].isalpha() or table_name[0] == "_"):
        table_name = "T_" + table_name
    return table_name


def upload_csv_to_snowflake(csv_file, conn):
    """Upload a single CSV file to Snowflake"""
    try:
        # Read CSV file
        logger.info(f"Reading CSV file: {csv_file}")
        df = pd.read_csv(csv_file)

        if df.empty:
            logger.warning(f"CSV file {csv_file} is empty, skipping...")
            return False

        # Generate table name from filename
        filename = os.path.basename(csv_file)
        table_name = sanitize_table_name(filename)

        logger.info(f"Uploading {filename} to table {table_name} with {len(df)} rows")

        # Upload to Snowflake
        success, nchunks, nrows, _ = write_pandas(
            conn=conn,
            df=df,
            table_name=table_name,
            auto_create_table=True,
            overwrite=True,
            quote_identifiers=False,
        )

        if success:
            logger.info(
                f"Successfully uploaded {filename} to {table_name} ({nrows} rows)"
            )
            return True
        else:
            logger.error(f"Failed to upload {filename}")
            return False

    except Exception as e:
        logger.error(f"Error uploading {csv_file}: {e}")
        return False


def main():
    """Main function to upload all CSV files"""
    try:
        # Get all CSV files
        csv_files = get_csv_files()

        if not csv_files:
            logger.info("No CSV files found in the script directory")
            return

        # Create Snowflake connection
        conn = create_snowflake_connection()

        # Upload each CSV file
        successful_uploads = 0
        failed_uploads = 0

        for csv_file in csv_files:
            if upload_csv_to_snowflake(csv_file, conn):
                successful_uploads += 1
            else:
                failed_uploads += 1

        # Close connection
        conn.close()

        # Summary
        logger.info(
            f"Upload completed: {successful_uploads} successful, {failed_uploads} failed"
        )

    except Exception as e:
        logger.error(f"Script execution failed: {e}")
        raise


if __name__ == "__main__":
    main()
