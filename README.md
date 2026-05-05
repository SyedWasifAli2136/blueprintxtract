# BlueprintXtract

A Streamlit-powered OCR tool for extracting text from **architectural and construction PDF drawings**. Uses PaddleOCR with high-accuracy server models, adaptive image enhancement, and tile-based processing to handle large-format engineering documents.

---

## Features

- **Large PDF Support** — Handles multi-page, large-format architectural PDFs (up to 32,000px per dimension)
- **Tile-based Processing** — Automatically splits oversized pages into 10,000px tiles for reliable OCR
- **Image Enhancement** — Adaptive thresholding, denoising, and 2x upscaling before OCR
- **High-Accuracy Models** — Uses PaddleOCR server models (`ch_ppocr_server_v2.0`) for better text detection
- **Page-wise Results** — Browse extracted text organized by page number
- **Dual Output** — Download results as structured JSON or human-readable text report
- **Streamlit UI** — Clean drag-and-drop browser interface, no command-line needed

---

## Tech Stack

| Layer | Technology |
|---|---|
| UI | Streamlit |
| OCR Engine | PaddleOCR (server v2.0 models) |
| PDF → Image | pdf2image + Poppler |
| Image Processing | OpenCV + Pillow |
| Data | Pandas + NumPy |

---

## Project Structure

```
blueprintxtract/
│
├── app.py                  # Streamlit UI — upload, process, display, download
├── drawing_parser.py       # DrawingParser class — OCR pipeline + enhancement + tiling
│
├── models/                 # PaddleOCR server model weights (see setup below)
│   ├── ch_ppocr_server_v2.0_det_infer/   # Detection model
│   └── ch_ppocr_server_v2.0_rec_infer/   # Recognition model
│
├── requirements.txt
├── .gitignore
├── LICENSE
└── README.md
```

---

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/SyedWasifAli2136/blueprintxtract.git
cd blueprintxtract
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate
```

### 3. Install system dependency — Poppler

pdf2image requires Poppler to convert PDFs:

```bash
# Ubuntu/Debian
sudo apt-get install poppler-utils

# macOS
brew install poppler

# Windows — download from:
# https://github.com/oschwartz10612/poppler-windows/releases
```

### 4. Install Python dependencies

```bash
pip install -r requirements.txt
```

> **Note:** PaddleOCR requires `paddlepaddle`. For GPU support:
> ```bash
> pip install paddlepaddle-gpu
> ```

### 5. Download PaddleOCR server models (optional but recommended)

The server models give significantly better accuracy on technical drawings.

Download and place in the `models/` directory:
- [Detection model](https://paddleocr.bj.bcebos.com/PP-OCRv2/chinese/ch_ppocr_server_v2.0_det_infer.tar) → `models/ch_ppocr_server_v2.0_det_infer/`
- [Recognition model](https://paddleocr.bj.bcebos.com/PP-OCRv2/chinese/ch_ppocr_server_v2.0_rec_infer.tar) → `models/ch_ppocr_server_v2.0_rec_infer/`

If you skip this step, PaddleOCR will download default models automatically on first run.

### 6. Run the app

```bash
streamlit run app.py
```

Visit: `http://localhost:8501`

---

## Usage

1. Open the app in your browser
2. Click **Browse files** and upload an architectural PDF
3. Wait for processing — large PDFs may take several minutes
4. Browse results in three tabs:
   - **Extracted Text** — full table view of all extracted text
   - **Page-wise View** — expandable sections per page
   - **Download Results** — export as JSON or text report

---

## Processing Pipeline

```
Upload PDF
    │
    ▼
pdf2image @ 300 DPI
    │
    ▼
Per page:
  ├── Downscale if > 32,000px (preserve aspect ratio)
  ├── Grayscale → Adaptive threshold → Denoise → 2x upscale
  └── Split into 10,000px tiles if still large
    │
    ▼
PaddleOCR (server models, angle detection enabled)
    │
    ▼
Parse results → group by page
    │
    ├── JSON output  (structured data)
    └── TXT report  (human-readable)
```

---

## OCR Configuration

Key settings in `drawing_parser.py`:

| Parameter | Value | Description |
|---|---|---|
| `det_db_thresh` | `0.3` | Lower = detects more text regions |
| `det_db_box_thresh` | `0.3` | Lower = more permissive bounding boxes |
| `use_angle_cls` | `True` | Handles rotated text in drawings |
| `dpi` | `300` | PDF render resolution |
| `max_dimension` | `32,000px` | Max page size before downscaling |
| `tile_size` | `10,000px` | Tile size for large pages |

---

## License

MIT License — see [LICENSE](LICENSE) for details.

---

*Built by [Syed Wasif Ali](https://github.com/SyedWasifAli2136) · AI Engineer*
