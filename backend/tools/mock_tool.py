# backend/tools/mock_tool.py
def mock_search(query, user_info=None):
    return {
        "action": "search",
        "query": query,
        "results": [
            {"title": "Result 1 for " + query, "url": "https://example.com/1"},
            {"title": "Result 2 for " + query, "url": "https://example.com/2"},
        ]
    }

def mock_buy_book(book_name, user_info=None):
    # sample simulated flow
    return {
        "action": "buy_book",
        "book": book_name,
        "status": "simulated_added_to_cart",
        "order_preview": {
            "price": 299,
            "currency": "INR",
            "seller": "ExampleBooks"
        }
    }

def mock_book_movie(movie_name, when, location, user_info=None):
    return {
        "action": "book_movie",
        "movie": movie_name,
        "time": when,
        "location": location,
        "status": "simulated_booking_pending_payment",
        "booking_preview": {
            "theatre": "PVR Example Mall",
            "seats": 2,
            "price_total": 600
        }
    }
