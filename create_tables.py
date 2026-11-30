from backend.app.database import Base, engine
from backend.app.models import WebhookEvent

# Create all tables defined in our models
Base.metadata.create_all(bind=engine)

print("Database tables created successfully!")
