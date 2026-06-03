import csv
from typing import List, Dict

class SpreadsheetImporter:
    @staticmethod
    def import_csv(filepath: str) -> List[Dict[str, str]]:
        imported_cards = []
        with open(filepath, mode='r', encoding='utf-8-sig') as file:
            reader = csv.DictReader(file)
            for row in reader:
                if 'word' in row and 'meaning' in row:
                    imported_cards.append({
                        "word": row['word'].strip(),
                        "meaning": row['meaning'].strip(),
                        "example": row.get('example', '').strip(),
                        "part_of_speech": row.get('part_of_speech', '').strip()
                    })
        return imported_cards