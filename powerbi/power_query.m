// Power Query M script for transforming data/diabetes_risk.csv in Power BI Desktop.
// Update the file path parameter below to match your local repository location.
let
    Source = Csv.Document(
        File.Contents("data/diabetes_risk.csv"),
        [Delimiter = ",", Columns = 19, Encoding = 65001, QuoteStyle = QuoteStyle.None]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    TypedTable = Table.TransformColumnTypes(
        PromotedHeaders,
        {
            {"patient_id", Int64.Type},
            {"age", Int64.Type},
            {"gender", type text},
            {"city", type text},
            {"bmi", type number},
            {"family_history_diabetes", type text},
            {"physical_activity_level", type text},
            {"diet_type", type text},
            {"smoking_status", type text},
            {"alcohol_consumption", type text},
            {"hours_sleep_per_night", type number},
            {"stress_level", Int64.Type},
            {"fasting_blood_sugar", Int64.Type},
            {"hba1c_level", type number},
            {"blood_pressure_systolic", Int64.Type},
            {"blood_pressure_diastolic", Int64.Type},
            {"waist_circumference_cm", type number},
            {"income_bracket", type text},
            {"diabetes_risk", type text}
        }
    ),
    ImputeEmptyToUnknown = Table.ReplaceValue(
        TypedTable,
        "",
        "Unknown",
        Replacer.ReplaceValue,
        {"smoking_status", "alcohol_consumption", "income_bracket"}
    ),
    ImputeNullToUnknown = Table.ReplaceValue(
        ImputeEmptyToUnknown,
        null,
        "Unknown",
        Replacer.ReplaceValue,
        {"smoking_status", "alcohol_consumption", "income_bracket"}
    ),
    AddedBmiCategory = Table.AddColumn(
        ImputeNullToUnknown,
        "bmi_category",
        each
            if [bmi] <= 18.5 then "Underweight"
            else if [bmi] <= 24.9 then "Normal"
            else if [bmi] <= 29.9 then "Overweight"
            else "Obese",
        type text
    )
in
    AddedBmiCategory
