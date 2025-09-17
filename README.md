# Dokayi - IRDP Dissertation Format Converter

A FastAPI backend for converting Word documents to LaTeX following IRDP (Institute of Rural Development Planning) dissertation guidelines.

## Features

- **Document Management**: Create, read, update, and delete dissertations
- **Chapter Management**: Add and manage chapters for each dissertation
- **File Upload**: Upload Word documents (.doc, .docx) for processing
- **LaTeX Generation**: Convert Word documents to IRDP-compliant LaTeX format
- **Background Processing**: Asynchronous document conversion
- **PostgreSQL Database**: Persistent storage for all data

## API Endpoints

### Dissertations
- `POST /dissertations/` - Create a new dissertation
- `GET /dissertations/` - Get list of dissertations
- `GET /dissertations/{id}` - Get dissertation by ID
- `PUT /dissertations/{id}` - Update dissertation
- `DELETE /dissertations/{id}` - Delete dissertation

### Chapters
- `POST /dissertations/{id}/chapters` - Add chapter to dissertation
- `GET /dissertations/{id}/chapters` - Get chapters for dissertation
- `PUT /chapters/{id}` - Update chapter
- `DELETE /chapters/{id}` - Delete chapter

### Files
- `POST /files/upload/{dissertation_id}` - Upload file for dissertation
- `GET /files/{id}` - Get file information
- `DELETE /files/{id}` - Delete file

### Conversion
- `POST /conversion/start` - Start document conversion
- `GET /conversion/jobs/{id}` - Get conversion job status
- `GET /conversion/dissertations/{id}/jobs` - Get conversion jobs for dissertation

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd dokayi
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your database configuration
```

5. Set up the database:
```bash
# Create PostgreSQL database
createdb dokayi

# Run migrations
alembic upgrade head
```

6. Run the application:
```bash
uvicorn app.main:app --reload
```

## Configuration

Create a `.env` file with the following variables:

```env
DATABASE_URL=postgresql://username:password@localhost:5432/dokayi
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

## Usage

1. **Create a Dissertation**: Use the `/dissertations/` endpoint to create a new dissertation with metadata.

2. **Add Chapters**: Use the `/dissertations/{id}/chapters` endpoint to add chapters to your dissertation.

3. **Upload Files**: Use the `/files/upload/{dissertation_id}` endpoint to upload Word documents.

4. **Start Conversion**: Use the `/conversion/start` endpoint to convert your dissertation to LaTeX format.

5. **Monitor Progress**: Use the `/conversion/jobs/{id}` endpoint to check the conversion status.

## IRDP Format Compliance

The generated LaTeX follows IRDP dissertation guidelines including:

- Proper page margins (4cm left, 2.5cm right, 4cm top, 2.5cm bottom)
- Double spacing throughout
- Times New Roman font
- Proper chapter and section formatting
- Title page with IRDP branding
- Required preliminary pages (Abstract, Declaration, Copyright, etc.)
- Bibliography formatting
- Table and figure caption formatting

## Development

### Database Migrations

To create a new migration:
```bash
alembic revision --autogenerate -m "Description of changes"
```

To apply migrations:
```bash
alembic upgrade head
```

### API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## License

This project is licensed under the MIT License.
