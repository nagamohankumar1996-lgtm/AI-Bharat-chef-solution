"""
Fix dish data format - convert old complex JSON to simple string arrays
"""
from sqlalchemy import text
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

# Now import after loading .env
from models.base import engine

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def fix_dish_data():
    """Fix dish data format in database"""
    
    logger.info("Starting dish data cleanup...")
    
    with engine.connect() as conn:
        # Get all dishes
        result = conn.execute(text("SELECT id, name, ingredients, steps FROM dishes"))
        dishes = result.fetchall()
        
        logger.info(f"Found {len(dishes)} dishes to check")
        
        for dish in dishes:
            dish_id, name, ingredients, steps = dish
            updated = False
            
            # Fix ingredients if they're complex objects
            if ingredients and isinstance(ingredients, list) and len(ingredients) > 0:
                if isinstance(ingredients[0], dict):
                    # Convert from [{"name": "x", ...}] to ["x"]
                    simple_ingredients = [ing.get('name', str(ing)) for ing in ingredients]
                    logger.info(f"Dish {dish_id} ({name}): Converting {len(ingredients)} ingredients")
                    import json
                    conn.execute(
                        text("UPDATE dishes SET ingredients = CAST(:ingredients AS json) WHERE id = :id"),
                        {"ingredients": json.dumps(simple_ingredients), "id": dish_id}
                    )
                    updated = True
            
            # Fix steps if they're complex objects
            if steps and isinstance(steps, list) and len(steps) > 0:
                if isinstance(steps[0], dict):
                    # Convert from [{"step_number": 1, "instruction": "x", ...}] to ["x"]
                    simple_steps = [step.get('instruction', str(step)) for step in steps]
                    logger.info(f"Dish {dish_id} ({name}): Converting {len(steps)} steps")
                    import json
                    conn.execute(
                        text("UPDATE dishes SET steps = CAST(:steps AS json) WHERE id = :id"),
                        {"steps": json.dumps(simple_steps), "id": dish_id}
                    )
                    updated = True
            
            # Fix expert_video_id if it's a string
            result = conn.execute(
                text("SELECT expert_video_id FROM dishes WHERE id = :id"),
                {"id": dish_id}
            )
            video_id = result.fetchone()[0]
            
            if video_id and isinstance(video_id, str):
                logger.info(f"Dish {dish_id} ({name}): Setting expert_video_id to NULL (was string)")
                conn.execute(
                    text("UPDATE dishes SET expert_video_id = NULL WHERE id = :id"),
                    {"id": dish_id}
                )
                updated = True
            
            if updated:
                conn.commit()
                logger.info(f"✅ Updated dish {dish_id} ({name})")
            else:
                logger.info(f"✓ Dish {dish_id} ({name}) already in correct format")
    
    logger.info("✅ Dish data cleanup complete!")

if __name__ == "__main__":
    fix_dish_data()
