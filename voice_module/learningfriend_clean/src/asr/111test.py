# # test_simple.py
# from modelscope.pipelines import pipeline
# from modelscope.utils.constant import Tasks
#
# # 直接绕过 FunASR，使用 Modelscope 原生接口
# asr_pipeline = pipeline(
#     task=Tasks.auto_speech_recognition,
#     model='damo/speech_paraformer-large_asr_nat-zh-cn-16k-common-vocab8404-pytorch'
# )
#
# # 测试
# result = asr_pipeline('1.wav')
# print(result)


from funasr import AutoModel

model = AutoModel(model="paraformer-zh")
result = model.generate('1.wav')
print(result)