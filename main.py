import argparse
from src.database import DatabaseConnection
from src.loaders import RoomLoader, StudentLoader
from src.queries import (
    RoomMixedGenderQuery, 
    RoomStudentCountQuery, 
    RoomsMaxAgeDifferenceQuery, 
    RoomsYoungestAverageQuery,
    RoomMixedGenderQueryExist
)
from src.formatters import JsonFormatter, XmlFormatter
import os
from datetime import datetime


def init_database_schema(db, use_indexes=False):
    cursor = db.get_cursor()
    if use_indexes:
        schema_file = 'sql/schema_indexes.sql'
        print("Creating tables WITH indexes...")
    else:
        schema_file = 'sql/schema.sql'
        print("Creating tables WITHOUT indexes...")

    with open(schema_file, 'r') as f:
        schema_sql = f.read()
    cursor.execute(schema_sql)
    db.commit()
    cursor.close()
    print("tables are created")

def load_data_to_db(students_path, rooms_path, db):
    room_loader = RoomLoader()
    room_count = room_loader.load_and_insert(rooms_path, db)
    print(f"Loaded {room_count} rooms")
    
    student_loader = StudentLoader()
    student_count = student_loader.load_and_insert(students_path, db)
    print(f"Loaded {student_count} students")

def execute_all_queries(db):
    results = {}
    explain_results = {}
    
    queries = {
        'room_student_count': RoomStudentCountQuery(),
        'youngest_average': RoomsYoungestAverageQuery(),
        'max_age_difference': RoomsMaxAgeDifferenceQuery(),
        'mixed_gender': RoomMixedGenderQuery(),
        'mixed_gender_exist': RoomMixedGenderQueryExist()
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
        
        execution_time = explain_data[0]['Execution Time']
        planning_time = explain_data[0]['Planning Time']
        print(f"  Planning: {planning_time:.2f} ms, Execution: {execution_time:.2f} ms")
    
    cursor.close()

    return results, explain_results

def save_performance_report(explain_results, use_indexes):
    os.makedirs('reports', exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    schema_type = "with_indexes" if use_indexes else "without_indexes"
    filename = f"performance_{schema_type}_{timestamp}.txt"
    filepath = os.path.join('reports', filename)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write("="*60 + "\n")
        f.write("PERFORMANCE REPORT\n")
        f.write("="*60 + "\n")
        f.write(f"Schema type: {schema_type}\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("\n")
        
        total_execution_time = 0
        total_planning_time = 0
        
        for query_name, explain_data in explain_results.items():
            plan = explain_data[0]
            exec_time = plan['Execution Time']
            planning_time = plan['Planning Time']
            total_cost = plan['Plan']['Total Cost']
            node_type = plan['Plan']['Node Type']
            
            total_execution_time += exec_time
            total_planning_time += planning_time
            
            f.write(f"Query: {query_name}\n")
            f.write(f"  Execution time: {exec_time:.2f} ms\n")
            f.write(f"  Planning time:  {planning_time:.2f} ms\n")
            f.write(f"  Total cost:     {total_cost:.2f}\n")
            f.write(f"  Node type:      {node_type}\n")
            f.write("\n")
        
        f.write("-" * 40 + "\n")
        f.write("SUMMARY:\n")
        f.write(f"Total execution time: {total_execution_time:.2f} ms\n")
        f.write(f"Total planning time:  {total_planning_time:.2f} ms\n")
        f.write(f"Total time:           {(total_execution_time + total_planning_time):.2f} ms\n")
    
    print(f"Performance report saved: {filepath}")

def main():
    parser = argparse.ArgumentParser(description='Students and Rooms Database Manager')
    parser.add_argument('--students', required=True, help='Path to students JSON file')
    parser.add_argument('--rooms', required=True, help='Path to rooms JSON file')
    parser.add_argument('--format', choices=['json', 'xml'], required=True, 
            help='Output format')
    parser.add_argument('--indexes', action='store_true', 
        help='Use schema with indexes for performance optimization')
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
        exec_time = plan['Execution Time']
        total_cost = plan['Plan']['Total Cost']
        print(f"  {query_name}: {exec_time:.2f} ms (cost: {total_cost:.2f})")
    
    if args.format == 'json':
        formatter = JsonFormatter()
    else:
        formatter = XmlFormatter()

    print("\nSaving reports...")
    formatter.save_reports(results)  
    save_performance_report(explain_results, args.indexes)

    db.disconnect()

if __name__=='__main__':
    main()
