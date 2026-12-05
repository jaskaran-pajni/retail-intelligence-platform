# Example retailer: merchandising and operations (fictional)

The example product catalogue has four categories: Electronics, Home, Fitness and Office. Example products include Wireless Headphones, Bluetooth Speaker, Yoga Mat, Desk Lamp and Notebook Set. The dataset contains synthetic customers and synthetic orders.

The merchandising team reviews best-selling categories and high-gross-profit product families every week. Teams compare online channels (Web, Mobile and Marketplace) and geographic markets (Quebec, Ontario, British Columbia, Alberta and Atlantic). Changes to promotions should be evaluated using controlled tests, not only correlations in historical sales.

A suggested operational workflow is to inspect return rate, gross margin, daily revenue variation, and product co-purchase patterns before proposing inventory changes. The current demo does not track real inventory balances, vendor purchase orders or supply lead times.

The co-purchase suggestions identify products bought by the same customer across separate orders. They do not indicate that items were bought in one checkout basket. Graph-based recommendations are optional via Neo4j; SQL produces the baseline in the standard installation.
