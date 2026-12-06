"""The 10 report questions, shown on the Admin FAQ page.

Each entry is one English question and the SQL that answers it.
Keep these in sync with the QUERIES section of the notebook.
"""

QUERIES = [
    {
        "question": "How many orders have each shipping status?",
        "sql": """
SELECT shippingStatus, COUNT(*) AS orderCount
FROM CUSTOMER_ORDER
GROUP BY shippingStatus
ORDER BY shippingStatus;
""",
    },
    {
        "question": "Which shipping statuses have at least two orders?",
        "sql": """
SELECT shippingStatus, COUNT(*) AS orderCount
FROM CUSTOMER_ORDER
GROUP BY shippingStatus
HAVING COUNT(*) >= 2
ORDER BY shippingStatus;
""",
    },
    {
        # SQLite has no ALL operator, so NOT EXISTS does the same job.
        "question": "Which books were published later than every book written by a British author?",
        "sql": """
SELECT candidate.ISBN, candidate.title, candidate.publicationYear
FROM BOOK AS candidate
WHERE NOT EXISTS (
    SELECT 1
    FROM BOOK AS b
    JOIN WRITTEN_BY AS w ON w.ISBN = b.ISBN
    JOIN AUTHOR AS a ON a.authorID = w.authorID
    WHERE a.nationality = 'British'
      AND b.publicationYear >= candidate.publicationYear
)
ORDER BY candidate.publicationYear, candidate.ISBN;
""",
    },
    {
        "question": "Which customers have placed at least one order that currently has a shipped status?",
        "sql": """
SELECT customerID, name
FROM CUSTOMER
WHERE customerID IN (
    SELECT customerID
    FROM CUSTOMER_ORDER
    WHERE shippingStatus = 'shipped'
)
ORDER BY customerID;
""",
    },
    {
        "question": "For each order, which customer placed it, and which books did it contain?",
        "sql": """
SELECT o.orderID, c.name, c.email, b.title, ct.quantity, ct.unitPriceAtPurchase
FROM CUSTOMER_ORDER AS o
JOIN CUSTOMER AS c ON c.customerID = o.customerID
JOIN CONTAINS AS ct ON ct.orderID = o.orderID
JOIN BOOK AS b ON b.ISBN = ct.ISBN
ORDER BY o.orderID;
""",
    },
    {
        "question": "How many copies of each book have been sold, and how much money did each book bring in?",
        "sql": """
SELECT b.title, SUM(ct.quantity) AS copiesSold, ROUND(SUM(ct.quantity * ct.unitPriceAtPurchase), 2) AS revenue
FROM BOOK AS b
JOIN CONTAINS AS ct ON ct.ISBN = b.ISBN
GROUP BY b.ISBN, b.title
ORDER BY revenue DESC;
""",
    },
    {
        "question": "Which books have never been ordered?",
        "sql": """
SELECT ISBN, title
FROM BOOK
WHERE ISBN NOT IN (
    SELECT ISBN
    FROM CONTAINS
)
ORDER BY ISBN;
""",
    },
    {
        "question": "Which administrators are not managing any orders?",
        "sql": """
SELECT a.adminID, a.adminName
FROM ADMINISTRATOR AS a
LEFT JOIN MANAGES_ORDERS AS mo ON mo.adminID = a.adminID
WHERE mo.orderID IS NULL
ORDER BY a.adminID;
""",
    },
    {
        "question": "What is the average review rating for each category?",
        "sql": """
SELECT cat.categoryName, COUNT(*) AS reviewCount, AVG(r.rating) AS averageRating
FROM CATEGORY AS cat
JOIN BOOK_CATEGORY AS bc ON bc.categoryID = cat.categoryID
JOIN REVIEW AS r ON r.ISBN = bc.ISBN
GROUP BY cat.categoryID, cat.categoryName
ORDER BY averageRating DESC;
""",
    },
    {
        "question": "Which customers have a billing address that is different from their shipping address?",
        "sql": """
SELECT customerID, name, shippingAddress, billingAddress
FROM CUSTOMER
WHERE billingAddress <> shippingAddress
ORDER BY customerID;
""",
    },
]
