# Students and Rooms Database Manager

A system for analyzing student and room data using PostgreSQL with query performance analysis.

## Features

### Core Queries:
1. **Student Count by Room** - count students per room (sorted by descending count)
2. **Rooms with Youngest Average Age** - top 5 rooms with the lowest average age
3. **Rooms with Maximum Age Difference** - top 5 rooms with the largest age gap between oldest and youngest students
4. **Mixed Gender Rooms** - rooms where students of different genders live

### Performance Analysis:
- Compare query performance with and without indexes
- Use EXPLAIN ANALYZE for detailed execution plan analysis
- Automatic performance report generation

### Output Formats:
- JSON - structured data
- XML - hierarchical format
- TXT - performance reports

## Project Structure

```
├── main.py                 # Main program file
├── docker-compose.yml      # PostgreSQL configuration
├── requirements.txt        # Python dependencies
├── .env                    # Database connection settings
├── sql/                    # SQL schemas
│   ├── schema.sql          # Schema without indexes
│   └── schema_indexes.sql  # Schema with indexes
├── sources/                # Source data
│   ├── students.json       # Student data (10,000 records)
│   └── rooms.json          # Room data (1,000 records)
├── reports/                # Auto-generated reports
│   ├── *.json              # Query results in JSON
│   ├── *.xml               # Query results in XML
│   └── performance_*.txt   # Performance reports
└── src/                    # Source code
    ├── database/           # Database connection
    │   └── connection.py   # DatabaseConnection class
    ├── loaders/            # Data loaders
    │   ├── base_loader.py  # Base class
    │   ├── room_loader.py  # Room loader
    │   └── student_loader.py # Student loader
    ├── queries/            # SQL queries
    │   ├── base_query.py   # Base class
    │   └── *.py            # Specific queries
    └── formatters/         # Output formatters
        ├── base_formatter.py # Base class with Template Method
        ├── json_formatter.py # JSON formatter
        └── xml_formatter.py  # XML formatter
```

## Installation and Usage

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Start PostgreSQL

```bash
docker compose up -d
```

### 3. Run the Program

#### Basic run (without indexes):
```bash
# JSON format
python main.py --students sources/students.json --rooms sources/rooms.json --format json

# XML format
python main.py --students sources/students.json --rooms sources/rooms.json --format xml
```

#### Run with indexes for performance analysis:
```bash
# JSON format with indexes
python main.py --students sources/students.json --rooms sources/rooms.json --format json --indexes

# XML format with indexes
python main.py --students sources/students.json --rooms sources/rooms.json --format xml --indexes
```

### 4. Analyze Results

After running the program, the `reports/` folder will contain:
- Query result files (`*.json` or `*.xml`)
- Performance reports (`performance_*.txt`)

## Command Line Parameters

- `--students` - path to JSON file with student data (required)
- `--rooms` - path to JSON file with room data (required)
- `--format` - output format: `json` or `xml` (required)
- `--indexes` - use schema with indexes (optional)

## Database Configuration

PostgreSQL connection settings are in the `.env` file:

```
DB_HOST=localhost
DB_PORT=5432
DB_NAME=students_db
DB_USER=postgres
DB_PASSWORD=postgres
```

## Architecture

The project is built on SOLID principles to ensure code readability and extensibility.

### Design Patterns Used:

- **Template Method** - in `BaseFormatter` for uniform report saving
- **Strategy** - for output formatter selection (JSON/XML)
- **Command** - each SQL query is encapsulated in a separate class

### Core Components:

#### Database:
- `DatabaseConnection` - PostgreSQL connection management
- Uses environment variables from `.env` file

#### Data Loading:
- `BaseLoader` - base class for loading JSON data
- `RoomLoader` - room data loading
- `StudentLoader` - student data loading

#### Query Execution:
- `BaseQuery` - base class for SQL queries with `execute()` method
- Each query implemented in a separate class
- Automatic conversion of results to Python dictionaries

#### Formatting and Saving:
- `BaseFormatter` - base class with Template Method pattern
- `JsonFormatter` - JSON formatting with Decimal support
- `XmlFormatter` - XML structure formatting
- Automatic `reports/` folder creation and file saving

### Performance Analysis:

The program uses **EXPLAIN ANALYZE** for detailed analysis:
- Planning and execution time for each query
- Operation costs in PostgreSQL units
- Execution plan node types (Sort, Hash Join, Aggregate, etc.)
- Performance comparison with and without indexes

## Example Results

### Query Results (JSON format):
```json
{
  "room_student_count": [
    {
      "room_id": 679
      "room_name": "Room #679",
      "student_count": 15
    }
  ],
  "youngest_average": [
    {
      "room_id": 661,
      "avg_age": 19.33
    }
  ],
  "max_age_difference": [
    {
      "room_id": 123 
      "room_name": "Room #123",
      "age_difference": 8.5
    }
  ],
  "mixed_gender": [
    {
      "room_id": 456
      "room_name": "Room #456"
    }
  ]
}
```

### Performance Report (TXT format):
```
============================================================
PERFORMANCE REPORT
============================================================
Schema type: with_indexes
Generated: 2024-12-20 23:04:00

Query: room_student_count
  Execution time: 2.54 ms
  Planning time:  0.23 ms
  Total cost:     342.18
  Node type:      Sort

Query: youngest_average
  Execution time: 12.93 ms
  Planning time:  0.31 ms
  Total cost:     377.35
  Node type:      Limit

----------------------------------------
SUMMARY:
Total execution time: 30.02 ms
Total planning time:  0.90 ms
Total time:           30.91 ms
```

### XML format:
```xml
<results>
  <room_student_count>
    <row>
      <room_name>Room #679</room_name>
      <student_count>15</student_count>
    </row>
  </room_student_count>
  <youngest_average>
    <row>
      <id>661</id>
      <name>Room #661</name>
      <avg_age>19.33</avg_age>
    </row>
  </youngest_average>
</results>
```

## Performance Analysis

### Index Testing Considerations:

With the current data volume (10,000 students, 1,000 rooms), indexes may **degrade** performance for the following reasons:

1. **Small data volume** - PostgreSQL chooses full table scan as more efficient
2. **Query types** - aggregating queries (COUNT, AVG) often require processing all records
3. **Index overhead** - additional operations for maintaining indexes exceed the benefits

### Recommendations:
- Indexes are effective on large data volumes (100K+ records)
- For accurate testing, use production-like data
- Analyze execution plans through EXPLAIN ANALYZE

## Shutdown

```bash
# Stop PostgreSQL
docker compose down

# Complete cleanup (including volumes)
docker compose down -v
```