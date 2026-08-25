import asyncio
import os
from app.core.database import AsyncSessionLocal, init_db
from app.services.survey_service import SurveyService
from app.core.config import settings

async def main():
    # Remove existing SQLite DB file to ensure clean state
    db_file = "myntrapulse.db"
    if os.path.exists(db_file):
        try:
            os.remove(db_file)
            print(f"Removed existing database file: {db_file}")
        except Exception as e:
            print(f"Warning: Could not remove database file: {e}")
            
    await init_db()
    
    excel_path = r"d:\PM Fellowship (Projects)\1_Grad_Project\MYNTRA AI DISCOVERY ENGINE\data\Myntra Wishlist Shopping Experience.xlsx"
    if not os.path.exists(excel_path):
        print(f"Excel file not found at {excel_path}")
        return
        
    with open(excel_path, "rb") as f:
        file_bytes = f.read()
        
    filename = "Myntra Wishlist Shopping Experience.xlsx"
    
    async with AsyncSessionLocal() as session:
        service = SurveyService(db=session)
        try:
            res = await service.import_google_form_export(file_bytes, filename)
            print(f"Import status: {res.status}")
            print(f"Total raw rows: {res.total_raw_rows}")
            print(f"New responses ingested: {res.new_responses_ingested}")
            print(f"Duplicates detected: {res.duplicates_detected}")
            print(f"Eligible count: {res.eligible_count}")
            print(f"Ineligible count: {res.ineligible_count}")
            print(f"Message: {res.message}")
        except Exception as e:
            print(f"Error during import: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
