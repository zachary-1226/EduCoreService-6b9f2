from django.http import HttpResponse
from rest_framework.response import Response
from rest_framework import viewsets
from .models import Users, Access, APIAllProducts, LessonViews, Products, APICurrentProduct, APIProductStatistics
from .serializers import APIAllProductsSerializer, APICurrentProductSerializer, APIProductStatisticsSerializer
from rest_framework import generics


from rest_framework.response import Response
from rest_framework.views import APIView

class AllProductsView(APIView):
    def get(self, request):
        id = self.request.GET.get('id')
        
        # 如果未传递参数，则返回错误提示。
        if id is None:
            return HttpResponse('未传递参数 "id"')
        
        # 查找用户对象。
        try:
            current_user = Users.objects.get(pk=id)
        except:
            return HttpResponse('未找到对应 ID 的用户')
        
        # 获取用户的可用产品列表。
        access = Access.objects.filter(user=current_user.id)
            
        products = []
        
        # 生成产品列表
        for access_obj in access:
            products.append(access_obj.available_products)
            
        APIAllProducts.objects.all().delete() # 清空历史请求数据。
            
        for product in products:
            for lesson in product.lessons.all():
                # 遍历产品的每个课时。
                
                new_APIAllProducts_object = APIAllProducts() # 创建响应模型对象。
                new_APIAllProducts_object.lesson_name = lesson.name # 课时名称。
                new_APIAllProducts_object.lesson_url = lesson.url # 课时链接。
                
                # 获取课时对象引用
                lessonViews_object = LessonViews.objects.filter(lesson = lesson, user=current_user).first()
                
                # 如果用户未观看该课时，则使用默认值。
                if lessonViews_object is None:
                    new_APIAllProducts_object.datetime = '0001-01-01 00:00:01' # 设置默认日期。
                    new_APIAllProducts_object.status = False # 设置未观看状态。
                
                else:
                    new_APIAllProducts_object.datetime = lessonViews_object.datetime # 设置观看日期。
                    new_APIAllProducts_object.status = lessonViews_object.status # 设置观看状态。
                    
                new_APIAllProducts_object.save() # 保存数据对象。
                
        queryset = APIAllProducts.objects.all() # 获取所有生成的数据。
        serializer_class = APIAllProductsSerializer(instance=queryset, many=True) # 序列化处理。
        return Response(serializer_class.data)
      
class CurrentProductView(APIView):
    def get(self, request):
        id = self.request.GET.get('id')
        product_id = self.request.GET.get('product_id')
        
        # 如果未传递参数，则返回错误提示。
        if id is None or product_id is None:
            return HttpResponse('未传递参数 "id" 或 "product_id"')
        
        # 查找用户对象。
        try:
            current_user = Users.objects.get(pk=id)
        except:
            return HttpResponse('未找到对应 ID 的用户')
        
        
        # 获取用户的可用产品列表。
        access = Access.objects.filter(user=current_user.id)
            
        products = []
        
        # 生成产品列表
        for access_obj in access:
            products.append(access_obj.available_products)
            
        
        # 根据 ID 查找产品。
        try:
            current_product = Products.objects.get(pk=product_id)
        except:
            return HttpResponse('未找到对应 ID 的产品')  
            
        if current_product not in products:
            return HttpResponse('用户无权访问该产品')
        
        
        APICurrentProduct.objects.all().delete() # 清空历史请求数据。
            
        for lesson in current_product.lessons.all():
            # 遍历产品的每个课时。
                
            new_APICurrentProduct_object = APICurrentProduct() # 创建响应模型对象。
            new_APICurrentProduct_object.lesson_name = lesson.name # 课时名称。
            new_APICurrentProduct_object.lesson_url = lesson.url # 课时链接。
                
            # 获取课时对象引用
            lessonViews_object = LessonViews.objects.filter(lesson = lesson, user=current_user).first()
                
            # 如果用户未观看该课时，则使用默认值。
            if lessonViews_object is None:
                new_APICurrentProduct_object.datetime = '0001-01-01 00:00:01' # 设置默认日期。
                new_APICurrentProduct_object.status = False # 设置未观看状态。
                new_APICurrentProduct_object.viewing_time_in_seconds = 0 # 设置观看时长。
                
            else:
                new_APICurrentProduct_object.datetime = lessonViews_object.datetime # 设置观看日期。
                new_APICurrentProduct_object.status = lessonViews_object.status # 设置观看状态。
                new_APICurrentProduct_object.viewing_time_in_seconds = lessonViews_object.viewing_duration
                    
            new_APICurrentProduct_object.save() # 保存数据对象。
                
        queryset = APICurrentProduct.objects.all() # 获取所有生成的数据。
        serializer_class = APICurrentProductSerializer(instance=queryset, many=True) # 序列化处理。
        return Response(serializer_class.data)   
    
class StatisticsView(APIView):
    
    def get(self, request):
        products = Products.objects.all()
        
        APIProductStatistics.objects.all().delete()
        
        for product in products:
            new_APICurrentProduct_object = APIProductStatistics()
            
            # 设置默认值。
            new_APICurrentProduct_object.name = product.product_name
            new_APICurrentProduct_object.lessons_viewing_count = 0
            new_APICurrentProduct_object.lessons_viewing_time = 0
            new_APICurrentProduct_object.users_count = 0
            new_APICurrentProduct_object.product_purchase_percent = 0
            
            # 遍历产品的所有课时。
            for lesson in product.lessons.all():
                
                # 获取课时的所有观看数据。
                lesson_views = LessonViews.objects.filter(lesson=lesson)
                
                # 观看对象数量即为用户总观看次数。
                new_APICurrentProduct_object.lessons_viewing_count += lesson_views.count()
                
                # 遍历所有观看记录。
                for lesson_view in lesson_views.all():
                    # 累加每个用户的观看时长。
                    new_APICurrentProduct_object.lessons_viewing_time += lesson_view.viewing_duration
            
            # 获取产品访问权限，统计学员人数。
            access = Access.objects.filter(available_products=product)
            new_APICurrentProduct_object.users_count = access.count()
            
            # 获取平台所有用户对象。
            users = Users.objects.all()
            users_count = users.count() # 用户总数。
            # 计算产品购买转化率。
            new_APICurrentProduct_object.product_purchase_percent = \
                new_APICurrentProduct_object.users_count / users_count
            
            new_APICurrentProduct_object.save() # 保存数据对象。
            
        queryset = APIProductStatistics.objects.all() # 获取所有生成的数据。
        serializer_class = APIProductStatisticsSerializer(instance=queryset, many=True) # 序列化处理。
        return Response(serializer_class.data)  
    
        
    

