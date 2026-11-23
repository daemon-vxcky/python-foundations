from collections import Counter
from collections.abc import Iterable, Iterator
from typing import Any

def _clean_paths(paths: Iterable[Any]) -> Iterator[str]:
    """Helper Function to normalize the API paths

    Args:
        paths (Iterable[Any]): Collection of the API Paths

    Yields:
        str: Normalized API Path
    """
    for path in paths:
        if isinstance(path, str) and path.strip():
            path = path.lower()
            path = path.strip()
            path = path.partition('?')[0].rstrip('/') or ('/' if path.startswith('/') else '')
            if path:
                yield path
        

def compute_top_k_endpoints(paths: Iterable[Any], k: int) -> list[tuple[str, int]]:
    """Function to compute the K most popular endpoints.

    Args:
        paths (Iterable[Any]): The Collection of API Paths.
        k (int): the number of famous end points required.

    Returns:
        list[tuple[str, int]]: List of popular endpoints.
    """
    if k<=0:
        return []
    cleaned_paths = _clean_paths(paths=paths)
    frequency_count = Counter(cleaned_paths)
    frequency_count_list = sorted(frequency_count.items(), key=lambda item: (-item[1], item[0]))
    return frequency_count_list[:k]



api_paths = [
    "/v1/orders",
    "/v1/users/profile",
    "/v1/auth/login",
    "/v1/orders",
    "/v1/payments/charge",
    "/v1/auth/login",
    "/v1/inventory/stock",
    "/v1/users/profile",
    "/v1/catalog/items",
    "/v1/payments/charge",
    "/v1/auth/refresh",
    "/v1/webhooks/stripe",
    "/v1/catalog/items",
    "/v1/inventory/stock",
    "/v1/orders/",
    "/v1/auth/login?redirect=dashboard",
    "",
    "   ",
    None,
    "/v1/health",
    "/v1/metrics",
    "/V1/Orders",
]

if __name__=="__main__":
    print(compute_top_k_endpoints(paths=api_paths, k=5))
