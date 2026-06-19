/* 个人记账管理系统 - 通用脚本 */

// 自动关闭 Flash 消息
document.addEventListener('DOMContentLoaded', function() {
    var alerts = document.querySelectorAll('.alert-dismissible');
    alerts.forEach(function(alert) {
        setTimeout(function() {
            var bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });

    // 金额输入框自动聚焦
    var amountInput = document.getElementById('amount');
    if (amountInput && !amountInput.value) {
        amountInput.focus();
    }
});

// 金额格式化
function formatCurrency(amount) {
    return '¥' + parseFloat(amount).toFixed(2);
}
