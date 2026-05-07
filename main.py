




# from fastapi import FastAPI, File, UploadFile, HTTPException, Form
# import uvicorn
# import numpy as np
# from io import BytesIO
# from PIL import Image
# import tensorflow as tf
# import tf_keras as keras  # التعديل الأول: استدعاء مكتبة التوافق مع الموديلات القديمة
# from Disease_Information import model_mapping_dict, plant_disease_dict as disease_info
# from enum import Enum  # التعديل الجديد: استدعاء مكتبة Enum

# app = FastAPI(title="Plant Disease Detection API")
# models_cache = {}

# # التعديل الجديد: تعريف كلاس يحتوي على أسماء الموديلات عشان يظهر كقائمة منسدلة
# class PlantModelName(str, Enum):
#     apple = "Apple"
#     cherry = "Cherry"
#     corn = "Corn"
#     grape = "Grape"
#     peach = "Peach"
#     pepper = "Pepper"
#     potato = "Potato"
#     strawberry = "Strawberry"
#     tomato = "Tomato"

# def get_model(plant_name):
#     # تنظيف الكلمة من أي رموز أو مسافات أو علامات استفهام
#     clean_name = "".join(filter(str.isalnum, plant_name)).capitalize()
    
#     if clean_name not in model_mapping_dict:
#         supported = ", ".join(model_mapping_dict.keys())
#         raise HTTPException(status_code=404, detail=f"النبات '{clean_name}' غير مدعوم. المتاح: {supported}")
    
#     if clean_name not in models_cache:
#         path = model_mapping_dict[clean_name]['model_path']
#         # التعديل الثاني: استخدام keras بدلاً من tf.keras لقراءة الملفات بالصيغة القديمة
#         models_cache[clean_name] = keras.models.load_model(path)
#     return models_cache[clean_name], clean_name

# @app.post("/predict") 
# # التعديل الجديد: تغيير نوع plant_name ليكون من الكلاس PlantModelName
# async def predict(plant_name: PlantModelName = Form(...), file: UploadFile = File(...)):
#     # 1. تحميل الموديل (استخدمنا plant_name.value عشان ناخد النص الفعلي للنبات)
#     model, plant_key = get_model(plant_name.value)

#     # 2. معالجة الصورة لتناسب حجم إدخال الموديل (256x256)
#     data = await file.read()
#     image = Image.open(BytesIO(data)).convert('RGB').resize((256, 256))
#     img_array = np.array(image)
#     img_batch = np.expand_dims(img_array, 0)

#     # 3. التوقع
#     predictions = model.predict(img_batch)
#     class_idx = np.argmax(predictions[0])
    
#     # 4. تجميع النتائج من قاموس الأمراض
#     class_name = model_mapping_dict[plant_key]['classes'][class_idx]
#     confidence = float(np.max(predictions[0]))
#     info = disease_info.get(plant_key, {}).get(class_name, "لا توجد معلومات")

#     return {
#         "plant": plant_key,
#         "prediction": class_name,
#         "confidence": f"{confidence*100:.2f}%",
#         "details": info
#     }

# if __name__ == "__main__":
#     uvicorn.run(app, host="0.0.0.0", port=8000)






# from fastapi import FastAPI, File, UploadFile, HTTPException
# import uvicorn
# import numpy as np
# from io import BytesIO
# from PIL import Image
# import tensorflow as tf
# import tf_keras as keras  # لموديلات المرض القديمة
# from Disease_Information import model_mapping_dict, plant_disease_dict as disease_info

# app = FastAPI(title="PlantGuard Intelligent Detection API")

# # 1. قائمة النباتات بنفس الترتيب اللي دربنا عليه الـ Gatekeeper
# GATEKEEPER_CLASSES = ['Apple', 'Cherry', 'Corn', 'Grape', 'Peach', 'Pepper', 'Potato', 'Strawberry', 'Tomato']

# # 2. تحميل موديل التوجيه (Gatekeeper) في بداية تشغيل السيرفر
# print("⏳ جاري تحميل موظف التوجيه (Gatekeeper)...")
# gatekeeper_model = tf.keras.models.load_model('plant_gatekeeper_model_final.h5')
# print("✅ تم تحميل الـ Gatekeeper بنجاح!")

# models_cache = {}

# def get_model(plant_name):
#     # تنظيف الكلمة
#     clean_name = "".join(filter(str.isalnum, plant_name)).capitalize()
    
#     if clean_name not in model_mapping_dict:
#         supported = ", ".join(model_mapping_dict.keys())
#         raise HTTPException(status_code=404, detail=f"النبات '{clean_name}' غير مدعوم. المتاح: {supported}")
    
#     if clean_name not in models_cache:
#         path = model_mapping_dict[clean_name]['model_path']
#         # استخدام tf_keras (keras) لفتح الموديلات القديمة
#         models_cache[clean_name] = keras.models.load_model(path)
#     return models_cache[clean_name], clean_name

# # التعديل الجذري: Endpoint بيستقبل الصورة فقط بدون تحديد اسم النبات!
# @app.post("/predict") 
# async def predict(file: UploadFile = File(...)):
#     # قراءة الصورة مرة واحدة من المستخدم
#     data = await file.read()
#     image = Image.open(BytesIO(data)).convert('RGB')

#     # ==========================================
#     # المرحلة الأولى: التوجيه التلقائي (Gatekeeper)
#     # ==========================================
#     # 1. تجهيز الصورة لمقاس Gatekeeper (224x224 مع قسمة 255)
#     img_gk = image.resize((224, 224))
#     img_array_gk = np.array(img_gk) / 255.0
#     img_batch_gk = np.expand_dims(img_array_gk, 0)

#     # 2. التوقع
#     gk_predictions = gatekeeper_model.predict(img_batch_gk)
#     gk_confidence = float(np.max(gk_predictions[0]))
#     predicted_plant = GATEKEEPER_CLASSES[np.argmax(gk_predictions[0])]

#     # 3. خط الدفاع: فحص الـ Threshold
#     if gk_confidence < 0.80:
#         raise HTTPException(
#             status_code=400, 
#             detail=f"عذراً، الصورة غير واضحة أو لا تنتمي لنبات مدعوم. (أقرب تخمين: {predicted_plant} بنسبة {gk_confidence*100:.1f}%)"
#         )

#     # ==========================================
#     # المرحلة الثانية: تشخيص المرض (Routing)
#     # ==========================================
#     # 4. استدعاء الموديل الخاص بالنبات المكتشف تلقائياً
#     disease_model, plant_key = get_model(predicted_plant)

#     # 5. تجهيز الصورة لمقاس موديل المرض (256x256 بدون قسمة 255 حسب كودك القديم)
#     img_disease = image.resize((256, 256))
#     img_array_disease = np.array(img_disease)
#     img_batch_disease = np.expand_dims(img_array_disease, 0)

#     # 6. توقع المرض
#     disease_preds = disease_model.predict(img_batch_disease)
#     class_idx = np.argmax(disease_preds[0])
    
#     # 7. تجميع النتائج
#     class_name = model_mapping_dict[plant_key]['classes'][class_idx]
#     disease_confidence = float(np.max(disease_preds[0]))
#     info = disease_info.get(plant_key, {}).get(class_name, "لا توجد معلومات")

#     # إرجاع التقرير النهائي للـ Frontend
#     return {
#         "routing_info": {
#             "detected_plant": plant_key,
#             "gatekeeper_confidence": f"{gk_confidence*100:.2f}%"
#         },
#         "diagnosis_info": {
#             "prediction": class_name,
#             "confidence": f"{disease_confidence*100:.2f}%",
#             "details": info
#         }
#     }

# if __name__ == "__main__":
#     uvicorn.run(app, host="0.0.0.0", port=8000)






from fastapi import FastAPI, File, UploadFile, HTTPException
import uvicorn
import numpy as np
from io import BytesIO
from PIL import Image
import tensorflow as tf
import tf_keras as keras  # لموديلات المرض القديمة
from Disease_Information import model_mapping_dict, plant_disease_dict as disease_info

app = FastAPI(title="PlantGuard Intelligent Detection API v2")

# 1. القائمة الجديدة (10 فصائل) مرتبة أبجدياً زي ما اتدربت بالظبط
GATEKEEPER_CLASSES = [
    'Apple', 'Cherry', 'Corn', 'Grape', 
    'Not_Plant', # الكلاس العاشر الجديد
    'Peach', 'Pepper', 'Potato', 'Strawberry', 'Tomato'
]

# 2. تحميل موديل التوجيه الجديد اللي فيه 10 كلاسات
print("⏳ جاري تحميل موظف التوجيه الذكي (Gatekeeper v2)...")
gatekeeper_model = tf.keras.models.load_model('plant_gatekeeper_10_classes.h5')
print("✅ تم تحميل الـ Gatekeeper بنجاح!")

models_cache = {}

def get_model(plant_name):
    # تنظيف الكلمة
    clean_name = "".join(filter(str.isalnum, plant_name)).capitalize()
    
    if clean_name not in model_mapping_dict:
        supported = ", ".join(model_mapping_dict.keys())
        raise HTTPException(status_code=404, detail=f"النبات '{clean_name}' غير مدعوم. المتاح: {supported}")
    
    if clean_name not in models_cache:
        path = model_mapping_dict[clean_name]['model_path']
        # استخدام tf_keras (keras) لفتح الموديلات القديمة
        models_cache[clean_name] = keras.models.load_model(path)
    return models_cache[clean_name], clean_name

@app.post("/predict") 
async def predict(file: UploadFile = File(...)):
    # قراءة الصورة
    data = await file.read()
    image = Image.open(BytesIO(data)).convert('RGB')

    # ==========================================
    # المرحلة الأولى: الفلترة والتوجيه (Gatekeeper)
    # ==========================================
    img_gk = image.resize((224, 224))
    img_array_gk = np.array(img_gk) / 255.0
    img_batch_gk = np.expand_dims(img_array_gk, 0)

    # التوقع
    gk_predictions = gatekeeper_model.predict(img_batch_gk)
    gk_confidence = float(np.max(gk_predictions[0]))
    predicted_plant = GATEKEEPER_CLASSES[np.argmax(gk_predictions[0])]

    # 🛡️ خطوط الدفاع الذكية:
    # 1. لو الصورة اتصنفت كشيء غريب أو إنسان
    if predicted_plant == 'Not_Plant':
        raise HTTPException(
            status_code=400, 
            detail=f"عذراً، هذه ليست ورقة نبات. (تم التعرف على شيء آخر بنسبة {gk_confidence*100:.1f}%)"
        )
    
    # 2. لو الصورة لنبات بس الموديل مش متأكد (جودتها سيئة مثلاً)
    if gk_confidence < 0.80:
        raise HTTPException(
            status_code=400, 
            detail=f"الصورة غير واضحة. (أقرب تخمين: {predicted_plant} بنسبة {gk_confidence*100:.1f}%، يرجى رفع صورة أوضح)"
        )

    # ==========================================
    # المرحلة الثانية: تشخيص المرض (Routing)
    # ==========================================
    disease_model, plant_key = get_model(predicted_plant)

    img_disease = image.resize((256, 256))
    img_array_disease = np.array(img_disease)
    img_batch_disease = np.expand_dims(img_array_disease, 0)

    disease_preds = disease_model.predict(img_batch_disease)
    class_idx = np.argmax(disease_preds[0])
    
    class_name = model_mapping_dict[plant_key]['classes'][class_idx]
    disease_confidence = float(np.max(disease_preds[0]))
    info = disease_info.get(plant_key, {}).get(class_name, "لا توجد معلومات")

    return {
        "routing_info": {
            "detected_plant": plant_key,
            "gatekeeper_confidence": f"{gk_confidence*100:.2f}%"
        },
        "diagnosis_info": {
            "prediction": class_name,
            "confidence": f"{disease_confidence*100:.2f}%",
            "details": info
        }
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)