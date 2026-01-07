import argparse
import csv
import os
from datetime import datetime
from typing import Any, Dict, List, Tuple

from src.database import DatabaseConnection
from src.formatters import OutputFormat
from src.loaders import RoomLoader, StudentLoader
from src.queries import (
    RoomMixedGenderQuery,
    RoomMixedGenderQueryExist,
    RoomsMaxAgeDifferenceQuery,
    RoomStudentCountQuery,
    RoomsYoungestAverageQuery,
)


def init_database_schema(db: DatabaseConnection, use_indexes: bool = False) -> None:
    cursor = db.get_cursor()
    if use_indexes:
        schema_file = "sql/schema_indexes.sql"
        print("Creating tables WITH indexes...")
    else:
        schema_file = "sql/schema.sql"
        print("Creating tables WITHOUT indexes...")

    with open(schema_file, "r") as f:
        schema_sql = f.read()
    cursor.execute(schema_sql)
    db.commit()
    cursor.close()
    print("tables are created")


def load_data_to_db(
    students_path: str, rooms_path: str, db: DatabaseConnection
) -> None:
    room_loader = RoomLoader()
    room_count = room_loader.load_and_insert(rooms_path, db)
    print(f"Loaded {room_count} rooms")

    student_loader = StudentLoader()
    student_count = student_loader.load_and_insert(students_path, db)
    print(f"Loaded {student_count} students")


def execute_all_queries(
    db: DatabaseConnection,
) -> Tuple[Dict[str, List[Dict[str, Any]]], Dict[str, Any]]:
    results = {}
    explain_results = {}

    queries = {
        "room_student_count": RoomStudentCountQuery(),
        "youngest_average": RoomsYoungestAverageQuery(),
        "max_age_difference": RoomsMaxAgeDifferenceQuery(),
        "mixed_gender": RoomMixedGenderQuery(),
        "mixed_gender_exist": RoomMixedGenderQueryExist(),
    }

    cursor = db.get_cursor()

    for query_name, query_obj in queries.items():
        print(f"Executing {query_name}...")

        sql_query = query_obj.get_query()

        explain_sql = f"EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) {sql_query}"
        cursor.execute(explain_sql)
        explain_data = cursor.fetchone()[0]
        explain_results[query_name] = explain_data

        results[query_name] = query_obj.execute(db)

        execution_time = explain_data[0]["Execution Time"]
        planning_time = explain_data[0]["Planning Time"]
        print(f"  Planning: {planning_time:.2f} ms, Execution: {execution_time:.2f} ms")

    cursor.close()

    return results, explain_results


def save_performance_to_csv(
    explain_results: Dict[str, Any], use_indexes: bool, output_format: str
) -> None:
    os.makedirs("reports", exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    schema_type = "with_indexes" if use_indexes else "without_indexes"
    csv_filepath = os.path.join("reports", "_performance.csv")

    file_exists = os.path.exists(csv_filepath)

    with open(csv_filepath, "a", newline="", encoding="utf-8") as csvfile:
        fieldnames = [
            "timestamp",
            "schema_type",
            "query_name",
            "exec_time_ms",
            "plan_time_ms",
            "total_cost",
            "node_type",
            "output_format",
        ]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        if not file_exists:
            writer.writeheader()

        for query_name, explain_data in explain_results.items():
            plan = explain_data[0]
            writer.writerow(
                {
                    "timestamp": timestamp,
                    "schema_type": schema_type,
                    "query_name": query_name,
                    "exec_time_ms": round(plan["Execution Time"], 2),
                    "plan_time_ms": round(plan["Planning Time"], 2),
                    "total_cost": round(plan["Plan"]["Total Cost"], 2),
                    "node_type": plan["Plan"]["Node Type"],
                    "output_format": output_format,
                }
            )

    print(f"Performance data appended to: {csv_filepath}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Students and Rooms Database Manager")
    parser.add_argument("--students", required=True, help="Path to students JSON file")
    parser.add_argument("--rooms", required=True, help="Path to rooms JSON file")
    parser.add_argument(
        "--format",
        choices=[f.value for f in OutputFormat],
        required=True,
        help="Output format",
    )
    parser.add_argument(
        "--indexes",
        action="store_true",
        help="Use schema with indexes for performance optimization",
    )
    args = parser.parse_args()

    print("Connecting to database...")
    db = DatabaseConnection()

    print("Initializing database schema...")
    init_database_schema(db, args.indexes)

    load_data_to_db(args.students, args.rooms, db)

    print("Executing queries...")
    results, explain_results = execute_all_queries(db)

    print("\nQuery performance summary:")
    for query_name, explain_data in explain_results.items():
        plan = explain_data[0]
        exec_time = plan["Execution Time"]
        total_cost = plan["Plan"]["Total Cost"]
        print(f"  {query_name}: {exec_time:.2f} ms (cost: {total_cost:.2f})")

    output_format = OutputFormat(args.format)
    formatter = output_format.get_formatter()

    print("\nSaving reports...")
    formatter.save_reports(results)
    save_performance_to_csv(explain_results, args.indexes, args.format)

    db.disconnect()


if __name__ == "__main__":
    main()
