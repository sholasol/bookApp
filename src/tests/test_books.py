from unittest.mock import patch, AsyncMock

book_prefix = "/api/v1/books"

def test_get_books(test_client, fake_book_service, fake_session):
    with patch("src.books.routes.book_service", fake_book_service):
        fake_book_service.get_all_books = AsyncMock(return_value=[])

        headers = {"Authorization": "Bearer mock_token"}
        response = test_client.get(url=f"{book_prefix}/", headers=headers)

        assert response.status_code == 200
        fake_book_service.get_all_books.assert_called_once_with(fake_session)



