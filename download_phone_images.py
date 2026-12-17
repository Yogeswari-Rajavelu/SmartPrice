
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
from icrawler.builtin import BingImageCrawler

BASE_DIR = Path(__file__).resolve().parent
IMAGE_DIR = BASE_DIR / "static" / "images"
IMAGE_DIR.mkdir(parents=True, exist_ok=True)

phones = {
    "iphone16": "Apple iPhone 16 product photo",
    "samsung_s25": "Samsung Galaxy S25 product photo",
    "redmi_note14": "Redmi Note 14 5G product photo",
    "oneplus13": "OnePlus 13 product photo",
    "vivo_v50": "Vivo V50 product photo",
    "oppo_reno13": "OPPO Reno13 5G product photo",
    "realme14pro": "Realme 14 Pro 5G product photo",
    "motorola_edge50": "Motorola Edge 50 Fusion product photo",
}

for filename, search_term in phones.items():
    print(f"\nSearching for {search_term}")

    with TemporaryDirectory() as temp:
        crawler = BingImageCrawler(
            feeder_threads=1,
            parser_threads=1,
            downloader_threads=2,
            storage={"root_dir": temp}
        )
        crawler.crawl(keyword=search_term, max_num=1)

        images = [
            p for p in Path(temp).iterdir()
            if p.is_file() and p.suffix.lower() in
            (".jpg", ".jpeg", ".png", ".webp")
        ]

        if images:
            source = images[0]
            destination = IMAGE_DIR / f"{filename}{source.suffix.lower()}"
            shutil.copy2(source, destination)
            print(f"Saved: {destination.name}")
        else:
            print(f"FAILED: {filename}")

print("\nImage download process finished.")

