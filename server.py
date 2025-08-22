import pandas as pd
from fastapi import FastAPI, UploadFile, HTTPException
from fastapi.responses import FileResponse

from classify import classify

app = FastAPI()
# to runn >>> in terminal >>> uvicorn server:app --reload
@app.post("/classify/")
async  def classify_logs(file: UploadFile):
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="File must be a csv.")

    try:
        # read uploaded csv file
        df = pd.read_csv(file.file)
        if "source" not in df.columns or "log_message" not in df.columns:
            raise HTTPException(status_code=400, detail="csv must contain 'source' and 'log_message' columns.")


        # Perform Classification
        df['target_label'] = classify(list(zip(df['source'], df['log_message'])))

        # save modified file
        output_file = "resources/output.csv"
        df.to_csv(output_file, index=False)
        # print("File saved as output.csv")
        return FileResponse(output_file, media_type='text/csv')
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        file.file.close()
