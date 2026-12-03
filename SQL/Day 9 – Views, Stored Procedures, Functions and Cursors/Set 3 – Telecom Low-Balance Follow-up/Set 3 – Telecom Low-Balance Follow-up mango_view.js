
// =============================================
// FILE: mongo_view.js
// =============================================

// 1. Select database

db = db.getSiblingDB("TelecomDB");

// 2. Remove existing practice data
// WARNING: Deletes existing collection and view

db.vw_unread_notifications.drop();
db.notification_log.drop();

// 3. Create notification collection

db.createCollection("notification_log");

// 4. Insert sample notifications

db.notification_log.insertMany([
    {
        notificationId: 1,
        subscriberId: 101,
        subscriberName: "Arun",
        message: "Your balance is below 50.",
        type: "Low Balance",
        isRead: false,
        notificationDate: new Date()
    },
    {
        notificationId: 2,
        subscriberId: 101,
        subscriberName: "Arun",
        message: "Your plan will expire soon.",
        type: "Validity Alert",
        isRead: false,
        notificationDate: new Date()
    },
    {
        notificationId: 3,
        subscriberId: 102,
        subscriberName: "Priya",
        message: "Recharge successful.",
        type: "Recharge",
        isRead: true,
        notificationDate: new Date()
    },
    {
        notificationId: 4,
        subscriberId: 103,
        subscriberName: "Rahul",
        message: "Your balance is below 50.",
        type: "Low Balance",
        isRead: false,
        notificationDate: new Date()
    },
    {
        notificationId: 5,
        subscriberId: 103,
        subscriberName: "Rahul",
        message: "Special recharge offer available.",
        type: "Offer",
        isRead: true,
        notificationDate: new Date()
    },
    {
        notificationId: 6,
        subscriberId: 105,
        subscriberName: "Kumar",
        message: "Your balance is below 50.",
        type: "Low Balance",
        isRead: false,
        notificationDate: new Date()
    },
    {
        notificationId: 7,
        subscriberId: 105,
        subscriberName: "Kumar",
        message: "Please recharge immediately.",
        type: "Low Balance",
        isRead: false,
        notificationDate: new Date()
    },
    {
        notificationId: 8,
        subscriberId: 105,
        subscriberName: "Kumar",
        message: "Your plan validity is ending.",
        type: "Validity Alert",
        isRead: false,
        notificationDate: new Date()
    },
    {
        notificationId: 9,
        subscriberId: 106,
        subscriberName: "Divya",
        message: "Recharge successful.",
        type: "Recharge",
        isRead: true,
        notificationDate: new Date()
    }
]);

// 5. Display all notifications

print("\n===== ALL NOTIFICATIONS =====");

db.notification_log.find().forEach(
    doc => printjson(doc)
);

// 6. Create unread notification count view

db.createView(
    "vw_unread_notifications",
    "notification_log",
    [
        {
            $group: {
                _id: "$subscriberId",

                subscriberName: {
                    $first: "$subscriberName"
                },

                totalNotifications: {
                    $sum: 1
                },

                unreadCount: {
                    $sum: {
                        $cond: [
                            { $eq: ["$isRead", false] },
                            1,
                            0
                        ]
                    }
                },

                readCount: {
                    $sum: {
                        $cond: [
                            { $eq: ["$isRead", true] },
                            1,
                            0
                        ]
                    }
                }
            }
        },
        {
            $project: {
                _id: 0,
                subscriberId: "$_id",
                subscriberName: 1,
                totalNotifications: 1,
                unreadCount: 1,
                readCount: 1
            }
        },
        {
            $sort: {
                subscriberId: 1
            }
        }
    ]
);

// 7. Display unread count for every subscriber
// represented in the notification collection

print("\n===== UNREAD NOTIFICATION COUNT =====");

db.vw_unread_notifications.find().forEach(
    doc => printjson(doc)
);

// 8. Display subscribers with unread notifications

print("\n===== SUBSCRIBERS WITH UNREAD NOTIFICATIONS =====");

db.vw_unread_notifications.find({
    unreadCount: { $gt: 0 }
}).forEach(
    doc => printjson(doc)
);

// 9. Calculate total unread notifications

print("\nTotal Unread Notifications: " +
    db.notification_log.countDocuments({
        isRead: false
    })
);

// 10. Mark one notification as read

db.notification_log.updateOne(
    {
        notificationId: 1,
        subscriberId: 101
    },
    {
        $set: {
            isRead: true
        }
    }
);

print("\nNotification 1 marked as read.");

// 11. Display automatically updated view

print("\n===== UPDATED UNREAD COUNT =====");

db.vw_unread_notifications.find().forEach(
    doc => printjson(doc)
);

// 12. Display remaining unread notifications

print("\nRemaining Unread Notifications: " +
    db.notification_log.countDocuments({
        isRead: false
    })
);

// 13. Insert a new notification

db.notification_log.insertOne({
    notificationId: 10,
    subscriberId: 103,
    subscriberName: "Rahul",
    message: "Recharge now to continue services.",
    type: "Low Balance",
    isRead: false,
    notificationDate: new Date()
});

// 14. Display final view

print("\n===== FINAL NOTIFICATION SUMMARY =====");

db.vw_unread_notifications.find().forEach(
    doc => printjson(doc)
);

print("\nProgram executed successfully.");
