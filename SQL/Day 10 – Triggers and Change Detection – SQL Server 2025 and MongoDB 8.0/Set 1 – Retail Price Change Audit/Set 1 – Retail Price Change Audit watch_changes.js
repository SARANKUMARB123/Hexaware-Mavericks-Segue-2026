

// 1. Select database

db = db.getSiblingDB("RetailDB");

// 2. Create products collection if not available

if (!db.getCollectionNames().includes("products")) {
    db.createCollection("products");
}

// 3. Enable change stream pre-images and post-images

db.runCommand({
    collMod: "products",
    changeStreamPreAndPostImages: {
        enabled: true
    }
});

// 4. Insert sample products using upsert

const products = [
    {
        productId: 101,
        productName: "Laptop",
        costPrice: 30000,
        sellingPrice: 40000
    },
    {
        productId: 102,
        productName: "Mobile",
        costPrice: 10000,
        sellingPrice: 15000
    },
    {
        productId: 103,
        productName: "Keyboard",
        costPrice: 500,
        sellingPrice: 800
    },
    {
        productId: 104,
        productName: "Mouse",
        costPrice: 300,
        sellingPrice: 500
    },
    {
        productId: 105,
        productName: "Monitor",
        costPrice: 7000,
        sellingPrice: 10000
    }
];

products.forEach(product => {

    db.products.updateOne(
        { productId: product.productId },
        { $setOnInsert: product },
        { upsert: true }
    );

});

// 5. Display existing products

print("\n===== PRODUCT DETAILS =====");

db.products.find().forEach(
    doc => printjson(doc)
);

// 6. Define change stream pipeline

const pipeline = [
    {
        $match: {
            operationType: {
                $in: ["update", "replace"]
            }
        }
    }
];

// 7. Open MongoDB change stream

const changeStream = db.products.watch(
    pipeline,
    {
        fullDocument: "required",
        fullDocumentBeforeChange: "required"
    }
);

print("\n====================================");
print("PRODUCT PRICE CHANGE MONITOR");
print("====================================");
print("Waiting for product price changes...");
print("Press Ctrl+C to stop monitoring.");

// 8. Continuously monitor price changes

try {

    while (changeStream.hasNext()) {

        const change = changeStream.next();

        const oldDocument =
            change.fullDocumentBeforeChange;

        const newDocument =
            change.fullDocument;

        const oldPrice =
            oldDocument.sellingPrice;

        const newPrice =
            newDocument.sellingPrice;

        // Ignore updates that do not change price

        if (oldPrice === newPrice) {
            continue;
        }

        const difference = newPrice - oldPrice;

        print("\n===== PRICE CHANGE DETECTED =====");

        printjson({
            productId: newDocument.productId,
            productName: newDocument.productName,
            operation: change.operationType,
            oldPrice: oldPrice,
            newPrice: newPrice,
            priceDifference: difference,
            changeType: difference > 0
                ? "PRICE INCREASE"
                : "PRICE DECREASE",
            changedAt: change.wallTime
        });

        if (newPrice < newDocument.costPrice) {

            print("WARNING: Selling price is below cost!");

        } else {

            print("Price is above or equal to cost.");

        }

        print("================================");

    }

} catch (error) {

    print("Change stream stopped: " + error.message);

} finally {

    changeStream.close();

}
