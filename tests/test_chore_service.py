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

def make_message(
    message_id,
    user_id,
    created_at,
    text=None,
    attachments=None
):
    return {
        "id": message_id,
        "user_id": user_id,
        "created_at": created_at,
        "text": text,
        "attachments": attachments or [],
        "system": False
    }

def test_hashtag_after_picture():

    picture = make_message(
        "1", "resident1", 1000,
        attachments=[{"type": "image"}]
    )

    hashtag = make_message(
        "2", "resident1", 1600,
        text="#chore"
    )

    result = ChoreService.find_chore_submissions(
        [hashtag, picture],
        {"resident1"}
    )

    assert len(result) == 1
    assert result[0]["id"] == "1"

def test_hashtag_after_time_limit():

    picture = make_message(
        "1", "resident1", 1000,
        attachments=[{"type": "image"}]
    )

    hashtag = make_message(
        "2", "resident1", 1601,
        text="#chore"
    )

    result = ChoreService.find_chore_submissions(
        [hashtag, picture],
        {"resident1"}
    )

    assert len(result) == 0

def test_reply_to_picture():

    picture = make_message(
        "1", "resident1", 1000,
        attachments=[{"type": "image"}]
    )

    reply = make_message(
        "2", "resident1", 5000,
        text="#chore",
        attachments=[
            {
                "type": "reply",
                "reply_id": "1",
                "base_reply_id": "1"
            }
        ]
    )

    result = ChoreService.find_chore_submissions(
        [reply, picture],
        {"resident1"}
    )

    assert len(result) == 1
    assert result[0]["id"] == "1"

def test_reply_to_another_residents_picture():

    picture = make_message(
        "1", "resident1", 1000,
        attachments=[{"type": "image"}]
    )

    reply = make_message(
        "2", "resident2", 1100,
        text="#chore",
        attachments=[
            {
                "type": "reply",
                "reply_id": "1"
            }
        ]
    )

    result = ChoreService.find_chore_submissions(
        [reply, picture],
        {"resident1", "resident2"}
    )

    assert len(result) == 0

def test_multiple_chores_same_day():

    chores = [
        make_message("1", "resident1", 1000),
        make_message("2", "resident1", 2000)
    ]

    result = ChoreService.limit_to_one_chore_per_day(
        chores
    )

    assert len(result) == 1
    assert result[0]["id"] == "1"

def test_chores_on_different_days():

    chores = [
        make_message("1", "resident1", 1000),
        make_message("2", "resident1", 87400)
    ]

    result = ChoreService.limit_to_one_chore_per_day(
        chores
    )

    assert len(result) == 2

def test_different_residents_same_day():

    chores = [
        make_message("1", "resident1", 1000),
        make_message("2", "resident2", 1000)
    ]

    result = ChoreService.limit_to_one_chore_per_day(
        chores
    )

    assert len(result) == 2

def test_earliest_chore_retained():

    chores = [
        make_message("2", "resident1", 2000),
        make_message("1", "resident1", 1000)
    ]

    result = ChoreService.limit_to_one_chore_per_day(
        chores
    )

    assert len(result) == 1
    assert result[0]["id"] == "1"