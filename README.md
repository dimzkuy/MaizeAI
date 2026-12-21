# MaizeAI

MaizeAI is a web application that classifies corn leaf diseases from a photo. A user uploads an image or takes one with the device camera, and the system returns the predicted condition, a confidence score, and treatment suggestions. The interface is in Indonesian and is designed to be simple enough for farmers with limited technical experience.

The classifier recognizes four classes: Blight (Hawar Daun), Common Rust (Karat Daun), Gray Leaf Spot (Bercak Daun Abu-abu), and Healthy (Sehat).

## Features

| Feature | Description |
| --- | --- |
| Image input | Drag and drop an image or pick a file from the device |
| Camera capture | Take a photo in the browser with front and rear camera switching |
| Client validation | Accepts image files only, up to 10 MB, checked before upload |
| Disease prediction | Returns the predicted class and a confidence score |
| Treatment suggestions | Shows a short list of care recommendations for each class |
| PDF report | Downloads the prediction result as a PDF |
| Result persistence | Keeps the latest result in `sessionStorage` so a refresh does not lose it |

## Architecture

The project is split into a Next.js frontend and a FastAPI backend. The backend downloads an ONNX model from a Google Cloud Storage bucket at startup, caches it locally, and serves predictions through ONNX Runtime. Each image is converted to RGB, resized to 224x224, and normalized with the EfficientNet `preprocess_input` function before inference.

| Layer | Technology |
| --- | --- |
| Frontend | Next.js 16, React 19, Tailwind CSS 4, jsPDF, lucide-react |
| Backend | FastAPI, Uvicorn, ONNX Runtime, Pillow, NumPy, TensorFlow (preprocessing) |
| Model storage | Google Cloud Storage |
| Deployment | Docker, Cloud Build, Cloud Run (backend), Firebase Hosting (frontend) |

```
maizeai/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app and endpoints
│   │   ├── config.py            # Environment config, class names, image size
│   │   ├── routes/predict.py    # Preprocessing and inference
│   │   └── services/loadModel.py# ONNX model loading from GCS
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── app/                 # Pages: home, upload, result
│       ├── components/          # Header, footer, camera modal, overlays
│       └── lib/analysisStore.js # Result state with sessionStorage
└── cloudbuild.yaml              # Build and deploy backend to Cloud Run
```

## API

`GET /` returns a status message and the name of the loaded model architecture.

`POST /predict` accepts a multipart form with a `file` field and returns the prediction.

```json
{
  "prediction": "Common Rust",
  "confidence": 97.42
}
```

The values above are an example of the response format only.

## Getting Started

### Backend

Create `backend/.env` with the following variables.

```
GCS_BUCKET_NAME=your-bucket-name
GCS_MODEL_BLOB=path/to/model.onnx
MODEL_ARCHITECTURE=optional-display-name
```

`MODEL_ARCHITECTURE` is optional. If it is empty, the name is read from the ONNX metadata or derived from the blob file name. The backend uses Application Default Credentials to access the bucket, so authenticate first with `gcloud auth application-default login`.

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend

Create `frontend/.env.local` and point it to the backend.

```
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

```bash
cd frontend
npm install
npm run dev
```

The app runs at `http://localhost:3000`.

## Deployment

The backend is built and deployed to Cloud Run with `cloudbuild.yaml`, which expects the substitutions `_GCS_BUCKET_NAME` and `_GCS_MODEL_BLOB`.

```bash
gcloud builds submit --config cloudbuild.yaml \
  --substitutions=_GCS_BUCKET_NAME=your-bucket-name,_GCS_MODEL_BLOB=path/to/model.onnx
```

The frontend includes a Firebase Hosting configuration in `frontend/firebase.json`.

## Author

Dimas Cahyo Margono
