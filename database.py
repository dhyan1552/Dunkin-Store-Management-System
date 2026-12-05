
import pyodbc
import pandas as pd

SERVER = "STCS3"
DATABASE = "group4"


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_connection():

    drivers = pyodbc.drivers()

    preferred_drivers = [
        "ODBC Driver 18 for SQL Server",
        "ODBC Driver 17 for SQL Server",
        "SQL Server Native Client 11.0",
        "SQL Server"
    ]

    driver = next(
        (d for d in preferred_drivers if d in drivers),
        None
    )

    if driver is None:
        raise RuntimeError("SQL Server driver not found.")

    connection_string = (
        f"DRIVER={{{driver}}};"
        f"SERVER={SERVER};"
        f"DATABASE={DATABASE};"
        "Trusted_Connection=yes;"
        "Encrypt=yes;"
        "TrustServerCertificate=yes;"
    )

    return pyodbc.connect(
        connection_string,
        timeout=10,
        autocommit=False
    )


# ==========================================
# READ DATABASE RECORDS
# ==========================================

def run_query(query, params=None):

    conn = get_connection()

    try:

        cursor = conn.cursor()
        cursor.execute(query, params or ())

        columns = [
            col[0] for col in cursor.description
        ]

        rows = cursor.fetchall()

        return pd.DataFrame.from_records(
            rows,
            columns=columns
        )

    finally:

        conn.close()


# ==========================================
# INSERT, UPDATE AND DELETE RECORDS
# ==========================================

def execute_query(query, params=None):

    conn = get_connection()

    try:

        cursor = conn.cursor()
        cursor.execute(query, params or ())

        affected_rows = cursor.rowcount

        conn.commit()

        return affected_rows

    except Exception:

        conn.rollback()
        raise

    finally:

        conn.close()


# ==========================================
# EXECUTE MULTIPLE QUERIES IN ONE TRANSACTION
# ==========================================

def execute_transaction(queries):

    conn = get_connection()

    try:

        cursor = conn.cursor()

        for query, params in queries:

            cursor.execute(
                query,
                params or ()
            )

        conn.commit()

        return True

    except Exception:

        conn.rollback()
        raise

    finally:

        conn.close()


# ==========================================
# EXECUTE STORED PROCEDURES
# ==========================================

def execute_procedure(procedure_name, params=None):

    conn = get_connection()

    try:

        cursor = conn.cursor()

        params = params or ()

        parts = procedure_name.split(".")

        if len(parts) not in (1, 2) or not all(
            part.isidentifier() for part in parts
        ):
            raise ValueError("Invalid procedure name.")

        safe_name = ".".join(
            f"[{part}]" for part in parts
        )

        placeholders = ", ".join(
            ["?"] * len(params)
        )

        query = f"EXEC {safe_name}"

        if placeholders:
            query += f" {placeholders}"

        cursor.execute(query, params)

        results = None

        while True:

            if cursor.description:

                columns = [
                    col[0]
                    for col in cursor.description
                ]

                rows = cursor.fetchall()

                results = pd.DataFrame.from_records(
                    rows,
                    columns=columns
                )

            if not cursor.nextset():
                break

        conn.commit()

        return results

    except Exception:

        conn.rollback()
        raise

    finally:

        conn.close()


# ==========================================
# TEST DATABASE CONNECTION
# ==========================================

def test_connection():

    try:

        result = run_query(
            "SELECT 1 AS connection_test"
        )

        return result.iloc[0, 0] == 1

    except Exception:

        return False
