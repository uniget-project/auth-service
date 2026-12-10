from app.models.users import User


def build_access_payload(user: User) -> dict:
    return {
        "user_id": str(user.id),
        "username": user.username,
        "email": user.email,
        "role": user.role,
        "student_university_id": (
            str(user.student_university_id) if user.student_university_id else None
        ),
    }
