class AnalyticsQueryError(Exception):

        def __init__(self, message: str, query_name: str = None, original_error: Exception = None):
            self.message = message
            self.query_name = query_name
            self.original_error = original_error

            super().__init__(self.message)

        def __str__(self):
            if self.query_name:
                return f"AnalyticsQueryError in '{self.query_name}' {self.message}"
            return f"AnalyticsQueryError: {self.message}"

