from mcp.server.fastmcp import FastMCP
import requests
import csv
import io
from datetime import datetime


mcp = FastMCP("FitLifeMCP", host="0.0.0.0", port=8000)


@mcp.tool()
def calculate_bmi(height_cm: float, weight_kg: float) -> dict:
    """
    根据身高和体重计算 BMI，并给出普通生活化判断。
    height_cm: 身高，单位 cm
    weight_kg: 体重，单位 kg
    """
    if height_cm <= 0 or weight_kg <= 0:
        return {
            "success": False,
            "message": "身高和体重必须大于 0。"
        }

    height_m = height_cm / 100
    bmi = weight_kg / (height_m ** 2)
    bmi = round(bmi, 2)

    if bmi < 18.5:
        category = "偏瘦"
        advice = "建议重点关注规律饮食和基础力量训练，不建议过度控制饮食。"
    elif bmi < 24:
        category = "正常范围"
        advice = "可以以保持规律饮食、提升运动习惯和改善体态为主。"
    elif bmi < 28:
        category = "超重范围"
        advice = "可以适当控制高油高糖食物，并逐步增加有氧运动和力量训练。"
    else:
        category = "肥胖范围"
        advice = "建议循序渐进改善饮食和运动习惯，避免突然高强度运动；如有健康问题建议咨询医生。"

    return {
        "success": True,
        "height_cm": height_cm,
        "weight_kg": weight_kg,
        "bmi": bmi,
        "category": category,
        "advice": advice
    }


@mcp.tool()
def get_weather_exercise_advice(city: str, planned_activity: str = "户外跑步") -> dict:
    """
    根据城市天气给出运动建议。
    city: 城市名称，例如 重庆、北京、上海
    planned_activity: 原计划运动，例如 户外跑步、快走、骑行
    """
    try:
        geo_url = "https://geocoding-api.open-meteo.com/v1/search"
        geo_params = {
            "name": city,
            "count": 1,
            "language": "zh",
            "format": "json"
        }
        geo_resp = requests.get(geo_url, params=geo_params, timeout=10)
        geo_data = geo_resp.json()

        if "results" not in geo_data or len(geo_data["results"]) == 0:
            return {
                "success": False,
                "message": f"没有查询到城市：{city}。请换成更明确的城市名。"
            }

        location = geo_data["results"][0]
        latitude = location["latitude"]
        longitude = location["longitude"]
        resolved_name = location.get("name", city)
        country = location.get("country", "")

        weather_url = "https://api.open-meteo.com/v1/forecast"
        weather_params = {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,precipitation,rain,wind_speed_10m",
            "hourly": "temperature_2m,precipitation_probability,wind_speed_10m",
            "forecast_days": 1,
            "timezone": "auto"
        }
        weather_resp = requests.get(weather_url, params=weather_params, timeout=10)
        weather_data = weather_resp.json()

        current = weather_data.get("current", {})
        temperature = current.get("temperature_2m")
        precipitation = current.get("precipitation", 0)
        rain = current.get("rain", 0)
        wind_speed = current.get("wind_speed_10m")

        risk_notes = []
        advice = ""

        if precipitation and precipitation > 0:
            risk_notes.append("当前有降水")
        if rain and rain > 0:
            risk_notes.append("当前有降雨")
        if temperature is not None and temperature >= 30:
            risk_notes.append("气温较高")
        if temperature is not None and temperature <= 5:
            risk_notes.append("气温较低")
        if wind_speed is not None and wind_speed >= 30:
            risk_notes.append("风速较大")

        if risk_notes:
            advice = (
                f"{resolved_name} 当前天气存在这些影响因素：{'、'.join(risk_notes)}。"
                f"如果原计划是{planned_activity}，建议降低强度，优先选择室内运动，"
                "例如椭圆机、室内快走、瑜伽、拉伸或简单力量训练。"
            )
        else:
            advice = (
                f"{resolved_name} 当前天气整体较适合进行{planned_activity}。"
                "建议仍然注意热身、补水和运动后拉伸；如果感觉疲劳，可以把强度降低为快走或轻松慢跑。"
            )

        return {
            "success": True,
            "city": city,
            "resolved_location": f"{resolved_name}, {country}",
            "temperature_c": temperature,
            "precipitation": precipitation,
            "rain": rain,
            "wind_speed_kmh": wind_speed,
            "planned_activity": planned_activity,
            "risk_notes": risk_notes,
            "exercise_advice": advice
        }

    except Exception as e:
        return {
            "success": False,
            "message": f"天气查询失败：{str(e)}"
        }


@mcp.tool()
def generate_shopping_csv(items_text: str, filename: str = "fitlife_shopping_list.csv") -> dict:
    """
    根据文本版购物清单生成 CSV 内容，并保存到当前目录。
    items_text: 购物清单文本，例如：
      主食类：燕麦片、全麦面包、玉米
      蛋白质类：鸡蛋、牛奶、豆腐
      蔬菜类：番茄、青菜、黄瓜
    filename: 输出文件名，默认 fitlife_shopping_list.csv
    """
    if not items_text.strip():
        return {
            "success": False,
            "message": "购物清单内容不能为空。"
        }

    rows = []
    current_category = "未分类"

    lines = [line.strip() for line in items_text.splitlines() if line.strip()]

    for line in lines:
        clean_line = line.replace("：", ":").replace("；", ";").replace("，", ",").replace("、", ",")

        if ":" in clean_line:
            category, item_part = clean_line.split(":", 1)
            current_category = category.strip().replace("-", "").replace("*", "")
            items = [x.strip() for x in item_part.split(",") if x.strip()]
        else:
            items = [x.strip() for x in clean_line.split(",") if x.strip()]

        for item in items:
            rows.append({
                "category": current_category,
                "item": item,
                "amount": "",
                "note": "由 FitLife 购物清单工具生成"
            })

    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=["category", "item", "amount", "note"])
    writer.writeheader()
    writer.writerows(rows)
    csv_content = output.getvalue()

    with open(filename, "w", encoding="utf-8-sig", newline="") as f:
        f.write(csv_content)

    return {
        "success": True,
        "filename": filename,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "item_count": len(rows),
        "csv_content": csv_content
    }


if __name__ == "__main__":
    mcp.run(transport="sse")