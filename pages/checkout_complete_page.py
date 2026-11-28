from functools import partial
from pathlib import Path
from .base_page import BasePage


class CheckoutCompletePage(BasePage):
    path = "/checkout-complete.html"

    ############################################################################
    # Confirmation methods
    ############################################################################
    def get_confirmation_header(self) -> str:
        """The confirmation heading, "Thank you for your order!"."""
        return self.get_element_text(self._complete_header)

    ############################################################################
    # PDF receipt methods
    ############################################################################
    def download_pdf_order(self, folder: Path) -> Path:
        """Click "Generate PDF order" and wait until the PDF is saved in ``folder``; returns its path.

        ``folder`` is the browser's download folder (an empty folder per scenario, environment.py).
        """
        self.click_element(self._generate_pdf_button)
        return self.wait_until(partial(self.downloaded_pdf, Path(folder)), f"No PDF was downloaded into {folder}")

    def downloaded_pdf(self, folder: Path, driver=None) -> Path | bool:
        """The PDF in ``folder`` once Chrome has finished writing it (no .crdownload part file left)."""
        if list(folder.glob("*.crdownload")):
            return False
        pdfs = list(folder.glob("*.pdf"))
        return pdfs[0] if pdfs else False

    # --- Locators -------------------------------------------------------------
    # Confirmation
    _complete_header = "//*[@data-test='complete-header']"
    _generate_pdf_button = "//*[@data-test='generate-pdf-order']"
