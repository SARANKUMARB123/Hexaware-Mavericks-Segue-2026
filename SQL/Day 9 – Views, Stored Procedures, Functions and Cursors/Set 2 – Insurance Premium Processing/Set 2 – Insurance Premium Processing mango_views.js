
/* Insurance Policy Renewal Management System
   MongoDB - Unresolved Customer Complaints */

// 1. Create or select database
db = db.getSiblingDB("InsuranceDB");

// 2. Remove existing view and collection for fresh execution
db.vw_unresolved_complaints.drop();
db.customer_communications.drop();

// 3. Create collection
db.createCollection("customer_communications");

// 4. Insert sample customer communications
db.customer_communications.insertMany([
    {
        customerId: 101,
        customerName: "Arun",
        policyId: 1001,
        type: "Complaint",
        message: "Delay in claim settlement",
        status: "Unresolved",
        communicationDate: new Date("2026-12-01")
    },
    {
        customerId: 102,
        customerName: "Priya",
        policyId: 1002,
        type: "Complaint",
        message: "Incorrect premium amount",
        status: "Resolved",
        communicationDate: new Date("2026-12-01")
    },
    {
        customerId: 103,
        customerName: "Rahul",
        policyId: 1003,
        type: "Complaint",
        message: "Policy renewal issue",
        status: "Unresolved",
        communicationDate: new Date("2026-12-02")
    },
    {
        customerId: 104,
        customerName: "Asha",
        policyId: 1004,
        type: "Enquiry",
        message: "Need policy details",
        status: "Unresolved",
        communicationDate: new Date("2026-12-02")
    },
    {
        customerId: 105,
        customerName: "Kumar",
        policyId: 1005,
        type: "Complaint",
        message: "Payment failure",
        status: "Unresolved",
        communicationDate: new Date("2026-12-03")
    }
]);

// 5. Display all customer communications
print("\n===== ALL CUSTOMER COMMUNICATIONS =====");

db.customer_communications.find().forEach(
    doc => printjson(doc)
);

// 6. Create view for unresolved complaints
db.createView(
    "vw_unresolved_complaints",
    "customer_communications",
    [
        {
            $match: {
                type: "Complaint",
                status: "Unresolved"
            }
        },
        {
            $project: {
                _id: 0,
                customerId: 1,
                customerName: 1,
                policyId: 1,
                message: 1,
                status: 1,
                communicationDate: 1
            }
        }
    ]
);

// 7. Display unresolved complaints
print("\n===== UNRESOLVED COMPLAINTS =====");

db.vw_unresolved_complaints.find().forEach(
    doc => printjson(doc)
);

// 8. Count unresolved complaints
print("\nTotal Unresolved Complaints: " +
    db.vw_unresolved_complaints.countDocuments({}));

// 9. Resolve a customer complaint
db.customer_communications.updateOne(
    { customerId: 101 },
    {
        $set: {
            status: "Resolved"
        }
    }
);

print("\nCustomer 101 complaint resolved successfully.");

// 10. Display updated view
print("\n===== UPDATED UNRESOLVED COMPLAINTS =====");

db.vw_unresolved_complaints.find().forEach(
    doc => printjson(doc)
);

// 11. Count remaining unresolved complaints
print("\nRemaining Unresolved Complaints: " +
    db.vw_unresolved_complaints.countDocuments({}));

print("\nProgram executed successfully.");
