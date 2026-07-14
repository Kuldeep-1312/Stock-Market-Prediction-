# =========================
# GET TRADING SIGNAL
# =========================
def get_signal(sentiment_score):

    try:
        # ✅ Convert to float (safety)
        score = float(sentiment_score)

        # 🔥 LOGIC
        if score > 0.5:
            return {
                "signal": "BUY",
                "color": "buy"
            }

        elif score < -0.5:
            return {
                "signal": "SELL",
                "color": "sell"
            }

        else:
            return {
                "signal": "HOLD",
                "color": "hold"
            }

    except Exception as e:
        print("Signal Error:", e)

        return {
            "signal": "HOLD",
            "color": "hold"
        }