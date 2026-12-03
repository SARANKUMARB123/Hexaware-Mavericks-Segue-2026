const hospitalDB = db.getSiblingDB("HospitalDB");

// Create collection if it does not exist

if (!hospitalDB.getCollectionNames().includes("ward_alerts")) {
    hospitalDB.createCollection("ward_alerts");
}

const wardAlerts = hospitalDB.getCollection("ward_alerts");

// Monitor only newly inserted critical alerts

const pipeline = [
    {
        $match: {
            operationType: "insert",
            "fullDocument.severity": "critical"
        }
    }
];

let changeStream;

try {

    changeStream = wardAlerts.watch(pipeline);

    print("========================================");
    print("    HOSPITAL WARD ALERT MONITORING");
    print("========================================");
    print("Monitoring started successfully.");
    print("Waiting for critical ward alerts...");
    print("Press Ctrl+C to stop monitoring.");

    while (changeStream.hasNext()) {

        const change = changeStream.next();
        const alert = change.fullDocument;

        print("\n========== CRITICAL WARD ALERT ==========");

        print("Alert ID       : " + alert._id);
        print("Ward ID        : " + alert.wardId);
        print("Ward Name      : " + alert.wardName);
        print("Alert Type     : " + alert.alertType);
        print("Severity       : " + alert.severity);
        print("Capacity       : " + alert.capacity);
        print("Occupied Beds  : " + alert.occupiedBeds);
        print("Message        : " + alert.message);
        print("Alert Time     : " +
            (alert.createdAt || change.wallTime));

        print("Action         : Immediate attention required");

        print("=========================================");

    }

} catch (error) {

    print("\nError: " + error.message);
    print("Ensure MongoDB is running as a replica set");
    print("or a sharded cluster.");

} finally {

    if (changeStream) {
        changeStream.close();
    }

    print("Ward alert monitoring stopped.");
}
