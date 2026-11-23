mongo_view.js
// Use Database

use RetailDB

// Drop View if it already exists

db.order_status_summary.drop()

// Create View

db.createView(
    "order_status_summary",      // View Name
    "Orders",                    // Source Collection
    [
        {
            $group:
            {
                _id: "$OrderStatus",
                TotalOrders: { $sum: 1 }
            }
        },
        {
            $project:
            {
                _id: 0,
                OrderStatus: "$_id",
                TotalOrders: 1
            }
        }
    ]
)

View Output
db.order_status_summary.find().pretty()