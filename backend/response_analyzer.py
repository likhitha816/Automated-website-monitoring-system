def analyze_response(status_code, response_time, headers, content_length):

    # Analyze HTTP response status

    if 200 <= status_code < 300:
        status_message = "Successful"

    elif 300 <= status_code < 400:
        status_message = "Redirection"

    elif 400 <= status_code < 500:
        status_message = "Client Error"

    elif 500 <= status_code < 600:
        status_message = "Server Error"

    else:
        status_message = "Unknown Status"


    # Analyze website performance

    if response_time < 500:
        performance = "Excellent"

    elif response_time < 1000:
        performance = "Good"

    elif response_time < 3000:
        performance = "Average"

    else:
        performance = "Slow"


    # Extract HTTP headers

    content_type = headers.get(
        "Content-Type", "Unknown"
    )

    server = headers.get(
        "Server", "Unknown"
    )


    # Prepare analysis result

    analysis = {

        "status_code": status_code,

        "status_message": status_message,

        "response_time": response_time,

        "performance": performance,

        "content_type": content_type,

        "server": server,

        "response_size": content_length

    }

    return analysis