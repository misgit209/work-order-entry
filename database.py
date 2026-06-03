import pyodbc

def get_connection(
    # server="172.20.0.254,1433",
    # database="SEL2_Master",
    # username="cltte",
    # password="Cltte@#u2",

    server="KAMALESH-MIS2\\DEVELOPINGSQL",
    database="sel2_master",
    username="DEV",
    password="$@lzer%2026",
    driver="{ODBC Driver 17 for SQL Server}"
):
    try:
        conn_str = (
            f"DRIVER={driver};"
            f"SERVER={server};"
            f"DATABASE={database};"
            f"UID={username};"
            f"PWD={password};"
            f"Encrypt=no;"
            f"TrustServerCertificate=yes;"
            f"Connection Timeout=30;" 
            f"KeepAlive=1;"
        )
        conn = pyodbc.connect(conn_str, autocommit=False)
        print(f"[INFO] Connected to {database} on {server}")
        return conn
    except pyodbc.Error as e:
        print(f"[ERROR] Connection to {database} on {server} failed: {e}")
        return None