# Sudoku Solver Web App

A full-stack Sudoku solving web application that uses AI-powered OCR to read Sudoku puzzles from images and solve them automatically. Built with FastAPI, React, OpenCV, and PyTesseract.

## Features

- **Image Upload**: Drag and drop or browse to upload Sudoku images
- **OCR Processing**: Automatic digit recognition using PyTesseract with CNN fallback
- **Grid Detection**: Intelligent Sudoku grid detection and perspective correction
- **Puzzle Solving**: Fast backtracking algorithm with MRV (Minimum Remaining Values) heuristic
- **Solution Overlay**: Visual overlay showing the solution on the original image
- **Manual Input**: Fallback grid editor for manual puzzle entry
- **History**: Track and view previously solved puzzles
- **Real-time Processing**: Live status updates during image processing

## Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **SQLAlchemy 2.x** - Async database ORM
- **PostgreSQL** - Database
- **OpenCV** - Computer vision and image processing
- **PyTesseract** - OCR for digit recognition
- **Alembic** - Database migrations

### Frontend
- **React 18** - UI framework
- **TypeScript** - Type safety
- **Vite** - Build tool and dev server
- **Tailwind CSS** - Styling
- **React Router** - Client-side routing
- **Axios** - HTTP client

### Infrastructure
- **Docker** - Containerization
- **Docker Compose** - Multi-service orchestration
- **Nginx** - Web server for frontend

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Python 3.11+ (for local development)
- Node.js 20+ (for local development)

### Using Docker (Recommended)

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd sudoku-solver
   ```

2. **Copy environment file**
   ```bash
   cp env.example .env
   ```

3. **Start all services**
   ```bash
   make up
   # or
   docker-compose up -d
   ```

4. **Access the application**
   - Frontend: http://localhost:5173
   - API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

### Local Development

1. **Install dependencies**
   ```bash
   make install
   ```

2. **Start database**
   ```bash
   docker-compose up -d db
   ```

3. **Run migrations**
   ```bash
   cd server && alembic upgrade head
   ```

4. **Start backend**
   ```bash
   cd server && python -m uvicorn app.main:app --reload
   ```

5. **Start frontend**
   ```bash
   cd client && npm run dev
   ```

## Usage

### Uploading a Sudoku Image

1. Navigate to the home page
2. Drag and drop a Sudoku image or click "Choose File"
3. Click "Solve Puzzle" to process the image
4. View the solution overlay and download if needed

### Manual Input

1. Click "Show Manual Editor" on the home page
2. Enter the Sudoku digits in the grid
3. Click "Solve Manually" to get the solution

### Viewing History

1. Navigate to the History page
2. Browse previously solved puzzles
3. Click "View Solution" to see the overlay
4. Click "View Details" for more information

## API Endpoints

### Puzzles

- `POST /api/v1/puzzles/upload` - Upload and solve a Sudoku image
- `POST /api/v1/puzzles/solve` - Solve a manually entered puzzle
- `GET /api/v1/puzzles/{id}` - Get a specific puzzle
- `GET /api/v1/puzzles/` - List puzzles with pagination
- `GET /api/v1/puzzles/{id}/overlay.png` - Get solution overlay image
- `GET /api/v1/puzzles/{id}/warped.png` - Get warped grid image

### Health Check

- `GET /health` - Service health status

## Configuration

### Environment Variables

Copy `env.example` to `.env` and modify as needed:

```bash
# Database
DATABASE_URL=postgresql+psycopg://sudoku:sudoku@localhost:5432/sudoku

# Storage
STORAGE_DIR=/app/storage

# OCR
TESSERACT_CMD=/usr/bin/tesseract
USE_CNN_FALLBACK=0
OCR_CONFIDENCE_THRESHOLD=60.0

# API
ALLOWED_ORIGINS=http://localhost:5173,http://localhost:3000
DEBUG=false
LOG_LEVEL=INFO

# Frontend
VITE_API_URL=http://localhost:8000
```

### OCR Configuration

The application uses PyTesseract for digit recognition. You can adjust:

- `OCR_CONFIDENCE_THRESHOLD`: Minimum confidence for OCR (default: 60.0)
- `USE_CNN_FALLBACK`: Enable CNN fallback for low confidence (default: false)

## Development

### Available Commands

```bash
make help          # Show all available commands
make dev           # Start development environment
make build         # Build Docker images
make up            # Start all services
make down          # Stop all services
make logs          # Show service logs
make clean         # Remove all containers and volumes
make test          # Run tests
make migrate       # Run database migrations
make format        # Format code
make lint          # Lint code
make typecheck     # Type checking
```

### Project Structure

```
├── server/                 # Backend API
│   ├── app/
│   │   ├── api/           # API routes
│   │   ├── core/          # Configuration and database
│   │   ├── models/        # SQLAlchemy models
│   │   ├── schemas/       # Pydantic schemas
│   │   ├── services/      # Business logic
│   │   └── main.py        # FastAPI application
│   ├── alembic/           # Database migrations
│   └── tests/             # Backend tests
├── client/                # Frontend React app
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── pages/        # Page components
│   │   ├── lib/          # Utilities and API client
│   │   └── types/        # TypeScript types
│   └── public/           # Static assets
├── docker-compose.yml     # Docker services
├── Dockerfile.server      # Backend Dockerfile
├── Makefile              # Development commands
└── README.md             # This file
```

### Adding New Features

1. **Backend Changes**
   - Add new models in `server/app/models/`
   - Create schemas in `server/app/schemas/`
   - Implement services in `server/app/services/`
   - Add API routes in `server/app/api/`

2. **Frontend Changes**
   - Add components in `client/src/components/`
   - Create pages in `client/src/pages/`
   - Update types in `client/src/types/`
   - Add API methods in `client/src/lib/api.ts`

3. **Database Changes**
   ```bash
   cd server
   alembic revision --autogenerate -m "Description"
   alembic upgrade head
   ```

## Testing

### Backend Tests

```bash
cd server
pytest tests/ -v
```

### Frontend Tests

```bash
cd client
npm test
```

## Troubleshooting

### Common Issues

1. **Tesseract not found**
   - Ensure Tesseract is installed in the Docker container
   - Check `TESSERACT_CMD` environment variable

2. **Database connection failed**
   - Verify PostgreSQL is running
   - Check `DATABASE_URL` configuration
   - Run migrations: `make migrate`

3. **Image processing fails**
   - Check image format (JPG, PNG supported)
   - Ensure image contains a clear Sudoku grid
   - Verify OpenCV dependencies are installed

4. **Frontend can't connect to API**
   - Check API is running on port 8000
   - Verify CORS configuration
   - Check `VITE_API_URL` environment variable

### Logs

View service logs:

```bash
# All services
make logs

# Specific service
docker-compose logs -f api
docker-compose logs -f client
docker-compose logs -f db
```

### Reset Everything

```bash
make clean
make up
```

## Performance

### Optimization Tips

1. **Image Quality**: Use high-resolution, well-lit images for better OCR
2. **Grid Alignment**: Ensure the Sudoku grid is clearly visible and aligned
3. **Background**: Use images with good contrast between digits and background

### Benchmarks

- **OCR Processing**: ~2-5 seconds per image
- **Puzzle Solving**: <100ms for most puzzles
- **Total Processing**: ~3-8 seconds end-to-end

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Run linting and type checking
6. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- [OpenCV](https://opencv.org/) for computer vision
- [PyTesseract](https://github.com/madmaze/pytesseract) for OCR
- [FastAPI](https://fastapi.tiangolo.com/) for the web framework
- [React](https://reactjs.org/) for the frontend
- [Tailwind CSS](https://tailwindcss.com/) for styling
