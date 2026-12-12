from mcp.server.fastmcp import FastMCP
from database import queries

mcp = FastMCP("RetailMart MCP Server")    # creates mcp server instance

@mcp.tool()                                                    # registering a tool
def get_customer_details(customer_id: str) -> list:
    """Retrieve customer details and membership type using the customer ID"""

    return queries.get_customer_details(customer_id)


@mcp.tool()
def get_customer_orders(customer_id: str) -> list:
    """Retrieve all orders placed by a customer using the customer ID"""

    return queries.get_customer_orders(customer_id)


@mcp.tool()
def get_order_details(order_id: str) -> list:
    """Retrieve order details, purchased products, purchase prices,
    order date, delivery status and warranty duration"""

    return queries.get_order_details(order_id)


@mcp.tool()
def get_product_details(product_id: str) -> list:
    """Retrieve product details, current price, available stock
    and warranty duration using the product ID"""

    return queries.get_product_details(product_id)


@mcp.tool()
def search_products(keyword: str) -> list:
    """Search for products using a product name or category"""

    return queries.search_products(keyword)


@mcp.tool()
def get_return_status(order_id: str) -> list:
    """Retrieve existing return requests and their statuses
    using the order ID"""

    return queries.get_return_status(order_id)


if __name__ == "__main__":
    mcp.run(transport="stdio")