from src.services.chore_service import ChoreService


def test_valid_chore_submission():
    message = {
        "text": "Kitchen cleaned #chore",
        "attachments": [{"type": "image"}]
    }

    assert ChoreService.is_chore_submission(message) is True


def test_missing_hashtag():
    message = {
        "text": "Kitchen cleaned",
        "attachments": [{"type": "image"}]
    }

    assert ChoreService.is_chore_submission(message) is False


def test_missing_image():
    message = {
        "text": "Kitchen cleaned #chore",
        "attachments": []
    }

    assert ChoreService.is_chore_submission(message) is False


def test_uppercase_hashtag():
    message = {
        "text": "Kitchen cleaned #CHORE",
        "attachments": [{"type": "image"}]
    }

    assert ChoreService.is_chore_submission(message) is True


def test_system_message():
    message = {
        "user_id": "system",
        "system": True,
        "text": "#chore",
        "attachments": [{"type": "image"}]
    }

    assert ChoreService.is_chore_submission(message) is False


def test_null_text():
    message = {
        "text": None,
        "attachments": [{"type": "image"}]
    }

    assert ChoreService.is_chore_submission(message) is False


def test_invalid_hashtag():
    message = {
        "text": "#choreography",
        "attachments": [{"type": "image"}]
    }

    assert ChoreService.is_chore_submission(message) is False


def test_multiple_images():
    message = {
        "text": "Kitchen cleaned #chore",
        "attachments": [
            {"type": "image"},
            {"type": "image"}
        ]
    }

    assert ChoreService.is_chore_submission(message) is True