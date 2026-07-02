document.addEventListener("DOMContentLoaded", function () {
    // Auto-dismiss flash messages after 5 seconds.
    document.querySelectorAll(".alert").forEach(function (alertEl) {
        setTimeout(function () {
            var bsAlert = bootstrap.Alert.getOrCreateInstance(alertEl);
            bsAlert.close();
        }, 5000);
    });
});
