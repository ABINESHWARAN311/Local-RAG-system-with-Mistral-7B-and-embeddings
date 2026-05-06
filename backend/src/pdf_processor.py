import os
from pathlib import Path
from typing import List, Dict, Tuple
import pdfplumber
import io
from PIL import Image
import pytesseract
import logging

logger = logging.getLogger(__name__)


class PDFProcessor:
    """Extract text and images from PDFs"""

    def __init__(self):
        self.supported_formats = [".pdf"]

    def extract_text_and_images(self, pdf_path: str) -> Dict:
        """
        Extract text and images from PDF
        Returns: {
            'text': full_text,
            'images': list of (page_num, image_path),
            'metadata': {page_count, etc}
        }
        """
        try:
            result = {
                "text": "",
                "images": [],
                "metadata": {},
                "pages": []
            }

            with pdfplumber.open(pdf_path) as pdf:
                result["metadata"]["page_count"] = len(pdf.pages)
                result["metadata"]["title"] = pdf.metadata.get("Title", "Unknown")

                for page_num, page in enumerate(pdf.pages, 1):
                    page_data = {
                        "page_num": page_num,
                        "text": "",
                        "images": []
                    }

                    # Extract text from page
                    text = page.extract_text()
                    if text:
                        page_data["text"] = text
                        result["text"] += f"\n--- Page {page_num} ---\n{text}\n"

                    # Extract images from page
                    images = page.images
                    for img_num, img in enumerate(images, 1):
                        try:
                            # Get image bounding box
                            image_path = self._save_image(pdf_path, page_num, img_num, img)
                            if image_path:
                                page_data["images"].append(image_path)
                                result["images"].append((page_num, image_path))
                        except Exception as e:
                            logger.warning(f"Failed to extract image from page {page_num}: {e}")

                    result["pages"].append(page_data)

            return result

        except Exception as e:
            logger.error(f"Error processing PDF {pdf_path}: {e}")
            raise

    def _save_image(self, pdf_path: str, page_num: int, img_num: int, image_obj) -> str:
        """Save extracted image to disk"""
        try:
            pdf_name = Path(pdf_path).stem
            image_dir = Path("data/embeddings") / pdf_name
            image_dir.mkdir(parents=True, exist_ok=True)

            image_path = image_dir / f"page_{page_num}_img_{img_num}.png"

            # Extract and save image
            if isinstance(image_obj, dict) and "stream" in image_obj:
                image_data = image_obj["stream"].get_rawdata()
                with open(image_path, "wb") as f:
                    f.write(image_data)
            else:
                # Fallback: try to convert using PIL
                img = Image.open(io.BytesIO(image_obj))
                img.save(image_path)

            return str(image_path)
        except Exception as e:
            logger.warning(f"Failed to save image: {e}")
            return None

    def extract_text_with_ocr(self, pdf_path: str) -> str:
        """
        Extract text using OCR (for scanned PDFs)
        Note: Requires Tesseract to be installed on system
        """
        try:
            from pdf2image import convert_from_path
            images = convert_from_path(pdf_path)
            full_text = ""

            for page_num, image in enumerate(images, 1):
                text = pytesseract.image_to_string(image)
                full_text += f"\n--- Page {page_num} (OCR) ---\n{text}\n"

            return full_text
        except Exception as e:
            logger.error(f"OCR extraction failed for {pdf_path}: {e}")
            return ""

    def validate_pdf(self, file_path: str) -> bool:
        """Validate if file is a valid PDF"""
        try:
            with pdfplumber.open(file_path) as pdf:
                return len(pdf.pages) > 0
        except Exception as e:
            logger.error(f"Invalid PDF {file_path}: {e}")
            return False
