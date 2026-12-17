(function () {
    const canvas = document.getElementById("priceChart");
    const data = window.smartPriceHistory;
    if (!canvas || !data || !Array.isArray(data.values) || !data.values.length) return;

    const ctx = canvas.getContext("2d");
    const values = data.values.map(Number).filter(Number.isFinite);
    if (!values.length) return;

    const width = canvas.width;
    const height = canvas.height;
    const left = 75, right = 24, top = 25, bottom = 55;
    const min = Math.min(...values);
    const max = Math.max(...values);
    const spread = (max - min) || Math.max(1, max * 0.05);
    const x = i => left + (values.length === 1 ? 0 : i * (width - left - right) / (values.length - 1));
    const y = value => height - bottom - ((value - min) / spread) * (height - top - bottom);

    ctx.clearRect(0, 0, width, height);
    ctx.font = "13px Arial";
    ctx.fillStyle = "#b8c9e4";
    ctx.strokeStyle = "rgba(184,201,228,.35)";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(left, top);
    ctx.lineTo(left, height - bottom);
    ctx.lineTo(width - right, height - bottom);
    ctx.stroke();

    ctx.fillText("₹" + max.toFixed(0), 8, top + 5);
    ctx.fillText("₹" + min.toFixed(0), 8, height - bottom);
    ctx.strokeStyle = "#5ce1e6";
    ctx.lineWidth = 3;
    ctx.beginPath();
    values.forEach((value, index) => {
        if (index === 0) ctx.moveTo(x(index), y(value));
        else ctx.lineTo(x(index), y(value));
    });
    ctx.stroke();
    ctx.fillStyle = "#ffc86b";
    values.forEach((value, index) => {
        ctx.beginPath();
        ctx.arc(x(index), y(value), 4, 0, Math.PI * 2);
        ctx.fill();
    });
    ctx.fillStyle = "#b8c9e4";
    ctx.fillText("Search observations (oldest to newest)", left, height - 18);
})();
