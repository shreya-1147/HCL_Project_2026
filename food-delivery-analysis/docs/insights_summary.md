# Insights Summary

Findings below are from the 3,000 cleaned orders (2,990 valid orders after flagging 10 delivery-time outliers) across 40 restaurants. Because the dataset is synthetic, these numbers demonstrate the analysis method rather than real-world restaurant performance.

1. **Traffic is the largest recorded delay cause.**
   Out of 760 valid delayed orders, **Traffic** caused 243 delays (31.97%) with an average delay of 15.21 minutes. The next largest category is **Not recorded** at 179 orders (23.55%, average delay 4.22 minutes — mostly small delays where no reason was logged), followed by **Restaurant delay** (106 orders, 13.95%, highest average delay at 15.58 minutes), **Weather** (92 orders, 12.11%), **Rider shortage** (81 orders, 10.66%), and **Address issue** (59 orders, 7.76%).

2. **Late deliveries receive noticeably lower ratings.**
   Valid on-time orders (2,230 orders) average **28.32 minutes** delivery time and a **3.72** rating, while valid delayed orders (760 orders) average **51.99 minutes** delivery time and a **2.82** rating — a drop of **0.90 stars**.

3. **Farther distance leads to longer delivery times.**
   Across valid orders, `distance_km` and `delivery_min` show a moderate positive correlation (`r = 0.56`).

4. **South Indian is the fastest cuisine on average; North Indian is the slowest.**
   Among the 8 cuisines, **South Indian** averages **32.27 minutes** (475 valid orders, 3.89 avg rating), while **North Indian** averages **35.71 minutes** (307 valid orders, 3.14 avg rating).

5. **Top 10 ranking and the 30-order minimum rule.**
   **R020** ranks #1 with an average rating of **4.51** and **28.40 min** average delivery, closely followed by **R011** (4.49 rating, 28.42 min). **R025** and **R010** tie on average rating at **4.26**, and **R025** wins rank #3 because its average delivery time (30.58 min) is faster than **R010** (31.13 min). **R040** (`Spice Kitchen 40`) has a 5.0 average rating across 5 valid orders, so it is excluded from the top 10 by the 30-order threshold.
