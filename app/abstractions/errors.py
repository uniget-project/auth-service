class AuthError(Exception):
    pass

class InvalidCredentialsError(AuthError):
    pass


class UserAlreadyExistsError(AuthError):
    pass


class InvalidVerificationCodeError(AuthError):
    pass


class RateLimitedError(AuthError):
    pass


class InvalidRefreshTokenError(AuthError):
    pass


class UserNotFoundError(AuthError):
    pass


class SelfModificationError(AuthError):
    pass


class InvalidGpaError(AuthError):
    pass


class ExamResultNotFoundError(AuthError):
    pass


class ExamResultExistsError(AuthError):
    pass


class InvalidCursorError(AuthError):
    pass
