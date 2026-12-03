
const bankDB = db.getSiblingDB("BankDB");

// Create the fraud alerts collection if it does not exist
if (!bankDB.getCollectionNames().includes("fraud_alerts")) {
    bankDB.createCollection("fraud_alerts");
}

const fraudAlerts = bankDB.getCollection("fraud_alerts");

// Monitor only insert operations
const pipeline = [
    {
        $match: {
            operationType: "insert"
        }
    }
];

let changeStream;

try {
    changeStream = fraudAlerts.watch(pipeline);

    print("======================================");
    print("    BANK FRAUD ALERT MONITORING");
    print("======================================");
    print("Monitoring started successfully.");
    print("Waiting for new fraud alerts...");
    print("Press Ctrl+C to stop monitoring.");

    while (changeStream.hasNext()) {

        const change = changeStream.next();
        const alert = change.fullDocument;

        print("\n========== NEW FRAUD ALERT ==========");

        print("Alert ID      : " + alert._id);
        print("Account ID    : " + alert.accountId);
        print("Alert Type    : " + alert.alertType);
        print("Amount        : " + alert.amount);
        print("Severity      : " + alert.severity);
        print("Description   : " + alert.description);
        print("Alert Time    : " + alert.createdAt);

        if (alert.severity === "High") {
            print("Action        : Immediate investigation required");
        } else {
            print("Action        : Review the transaction");
        }

        print("=====================================");
    }

} catch (error) {

    print("\nError: " + error.message);
    print("Ensure MongoDB is running as a replica set.");

} finally {

    if (changeStream) {
        changeStream.close();
    }

    print("Fraud alert monitoring stopped.");
}
