import os
from paddleocr import PaddleOCR
import cv2
import numpy as np
from pdf2image import convert_from_path
import json
import logging
from PIL import Image
Image.MAX_IMAGE_PIXELS = None  # Disable pixel limit

class DrawingParser:
    def __init__(self):
        # Initialize PaddleOCR with better parameters for technical drawings
        self.ocr = PaddleOCR(
            use_angle_cls=True,  # Enable angle detection
            lang='en',           # English language
            det_db_thresh=0.3,   # Lower detection threshold for better text detection
            det_db_box_thresh=0.3, # Lower box threshold
            rec_model_dir='ch_ppocr_server_v2.0_rec_infer', # Use server model for better accuracy
            det_model_dir='ch_ppocr_server_v2.0_det_infer',
            show_log=False
        )
        
        # Setup logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)

    def enhance_image(self, image):
        """
        Enhance image quality for better OCR
        """
        try:
            # Convert to grayscale if image is color
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image.copy()

            # Apply adaptive thresholding
            binary = cv2.adaptiveThreshold(
                gray, 
                255, 
                cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                cv2.THRESH_BINARY, 
                11, 
                2
            )

            # Denoise
            denoised = cv2.fastNlMeansDenoising(binary)

            # Increase resolution
            scaled = cv2.resize(denoised, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)

            return scaled
        except Exception as e:
            self.logger.error(f"Error in image enhancement: {str(e)}")
            return image

    def split_image_into_tiles(self, image, tile_size=10000):
        """
        Split an image into smaller tiles for processing.
        """
        tiles = []
        h, w = image.shape[:2]
        for y in range(0, h, tile_size):
            for x in range(0, w, tile_size):
                tiles.append(image[y:y+tile_size, x:x+tile_size])
        return tiles

    def parse_ocr_results(self, results, page_number):
        """
        Parse OCR results and format the extracted text data.
        """
        text_data = []
        for line in results[0]:
            text = line[1][0]
            text_data.append({
                'text': text.strip(),
                'page': page_number
            })
        return text_data

    def process_pdf(self, pdf_path):
        try:
            self.logger.info(f"Converting PDF: {pdf_path}")
            pages = convert_from_path(pdf_path, dpi=300)  # Lower DPI

            all_text = []
            for i, page in enumerate(pages):
                self.logger.info(f"Processing page {i+1}/{len(pages)}")
                
                # Convert to OpenCV format
                img = cv2.cvtColor(np.array(page), cv2.COLOR_RGB2BGR)

                # Downscale if needed
                max_dimension = 32000
                if img.shape[0] > max_dimension or img.shape[1] > max_dimension:
                    scale_factor = min(max_dimension / img.shape[0], max_dimension / img.shape[1])
                    img = cv2.resize(img, (int(img.shape[1] * scale_factor), int(img.shape[0] * scale_factor)), interpolation=cv2.INTER_AREA)

                # Enhance image
                enhanced = self.enhance_image(img)

                # Split into tiles if still large
                if enhanced.shape[0] > 10000 or enhanced.shape[1] > 10000:
                    tiles = self.split_image_into_tiles(enhanced)
                    for tile in tiles:
                        result = self.ocr.ocr(tile, cls=True)
                        all_text.extend(self.parse_ocr_results(result, i + 1))
                else:
                    result = self.ocr.ocr(enhanced, cls=True)
                    all_text.extend(self.parse_ocr_results(result, i + 1))

            return all_text
        except Exception as e:
            self.logger.error(f"Error processing PDF: {str(e)}")
            return []

    def save_results(self, text_data, output_path):
        """
        Save the extracted text with metadata
        """
        try:
            # Create detailed report
            report = "Construction Drawing Analysis Report\n"
            report += "=" * 50 + "\n\n"

            # Group by pages
            pages = {}
            for item in text_data:
                page_num = item['page']
                if page_num not in pages:
                    pages[page_num] = []
                pages[page_num].append(item['text'])

            # Generate report
            for page_num, items in sorted(pages.items()):
                report += f"Page {page_num}\n"
                report += "-" * 30 + "\n"
                
                for text in items:
                    report += f"{text}\n"
                report += "\n"

            # Save report
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(report)

            # Also save raw data as JSON for further processing
            json_path = output_path.rsplit('.', 1)[0] + '.json'
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(text_data, f, indent=2, ensure_ascii=False)

            self.logger.info(f"Results saved to {output_path} and {json_path}")
            return True

        except Exception as e:
            self.logger.error(f"Error saving results: {str(e)}")
            return False

# # Usage example
# if __name__ == "__main__":
#     try:
#         # Initialize parser
#         parser = DrawingParser()
        
#         # Process PDF
#         pdf_path = "2023-039 - FLL Duplex - 1133-Architectural.pdf"  # Replace with your PDF path
#         text_data = parser.process_pdf(pdf_path)
        
#         # Save results
#         parser.save_results(text_data, "drawing_analysis_3.txt")
        
#         print(f"Found {len(text_data)} text elements in the drawing")
#         print("Analysis complete. Check drawing_analysis.txt and drawing_analysis.json for results")
        
#     except Exception as e:
#         print(f"Error: {str(e)}")
