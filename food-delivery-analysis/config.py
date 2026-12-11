SEED = 19
N_RESTAURANTS = 40
N_ORDERS = 3000
MIN_VALID_ORDERS = 30        # needed to be in the top 10
MAX_VALID_DELIVERY = 180     # minutes
TOP_N = 10

CUISINES = ["North Indian", "South Indian", "Chinese", "Pizza", "Biryani", "Burgers", "Desserts", "Healthy"]
CITIES = ["Delhi", "Noida", "Gurugram", "Lucknow", "Pune"]
DELAY_CAUSES = ["Traffic", "Weather", "Restaurant delay", "Rider shortage", "Address issue"]

# Oracle login comes from environment variables, don't write the password in code
# ORA_USER, ORA_PASSWORD, ORA_DSN   (example DSN: localhost:1521/XEPDB1)
