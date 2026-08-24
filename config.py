import os

BOT_TOKEN = os.getenv("BOT_TOKEN", "BOT_TOKENINI_SHUYERGA_YOZING")
ADMIN_ID = int(os.getenv("ADMIN_ID", "123456789"))
PORT = int(os.getenv("PORT", 8080))
DATABASE_URL = os.getenv("DATABASE_URL")

# Netlify sayt bo'limlari (# bilan)
SITE_MANUAL_URL = "https://premiumsmsx.netlify.app#api"
SITE_SERVICES_URL = "https://premiumsmsx.netlify.app#xizmatlar"

# External API Keys (Render .env sozlamalaridan olinadi)
TOPSMM_API_KEY = os.getenv("TOPSMM_API_KEY", "")
TOPSMM_API_URL = os.getenv("TOPSMM_API_URL", "https://topsmm.uz/api/v2")

FIVESIM_API_KEY = os.getenv("FIVESIM_API_KEY", "")
FIVESIM_API_URL = os.getenv("FIVESIM_API_URL", "https://5sim.net/v1")

