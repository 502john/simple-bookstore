# Page 7 walkthrough: images and captions

Layout: borderless two-column table, full width. Top row merged: 1-bookshelf.png.
Bottom row: 2-delete-refused.png (left), 3-admin-faq.png (right).
Caption under each image: bold feature name, then one sentence. Times New Roman 12 pt, like the other figure captions.

**Bookshelf.** We opened the home page, and the app loaded all four books from the SQLite database with their authors, prices and category colors.

**Delete protection.** We tried to delete Midnight Train, and the app refused because the book has orders and reviews, so it stayed in the database.

**Admin FAQ.** We chose question 1, and the app ran its SQL on the live database and showed the same counts as the query results in the appendix.

## More features

**Book detail.** We opened The Last Lighthouse from the shelf, and the app showed its category, author, price, year, stock and Priya Patel's review.

**Add book.** We filled in the Add book form for The Quiet Harbor and saved it, and the new book appeared in Manage books with its author and category.

**Database view.** We opened the CUSTOMER_ORDER table and filtered shippingStatus to "shipped", and the app narrowed the 4 orders down to the 2 shipped ones.
