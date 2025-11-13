from rest_framework import serializers
from .models import Category, Product, ProductImage, Banner, NavigationItem, Footer, AboutUs


class CategorySerializer(serializers.ModelSerializer):
    """Category Serializer"""
    product_count = serializers.SerializerMethodField()
    image_url = serializers.SerializerMethodField()
    
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description', 'image', 'image_url', 'is_active', 
                  'product_count', 'created_at']
        read_only_fields = ['id', 'created_at']
    
    def get_product_count(self, obj):
        return obj.products.filter(is_active=True).count()
    
    def get_image_url(self, obj):
        request = self.context.get('request')
        if request and obj.image:
            return request.build_absolute_uri(obj.image.url)
        return obj.image.url if obj.image else None


class ProductImageSerializer(serializers.ModelSerializer):
    """Product Image Serializer"""
    image_url = serializers.SerializerMethodField()
    
    class Meta:
        model = ProductImage
        fields = ['id', 'image', 'image_url', 'alt_text', 'is_primary', 'order']
    
    def get_image_url(self, obj):
        request = self.context.get('request')
        if request and obj.image:
            return request.build_absolute_uri(obj.image.url)
        return obj.image.url if obj.image else None


class ProductSerializer(serializers.ModelSerializer):
    """Product List Serializer"""
    category = CategorySerializer(read_only=True)
    category_id = serializers.IntegerField(write_only=True, required=False)
    primary_image = serializers.SerializerMethodField()
    is_in_stock = serializers.ReadOnlyField()
    
    class Meta:
        model = Product
        fields = ['id', 'name', 'slug', 'description', 'price', 'compare_at_price',
                  'category', 'category_id', 'stock', 'is_featured', 'is_bestseller',
                  'is_active', 'is_in_stock', 'primary_image', 'created_at']
        read_only_fields = ['id', 'created_at']
    
    def get_primary_image(self, obj):
        primary_img = obj.images.filter(is_primary=True).first()
        if primary_img:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(primary_img.image.url)
            return primary_img.image.url
        return None


class ProductDetailSerializer(serializers.ModelSerializer):
    """Product Detail Serializer with Image Gallery"""
    category = CategorySerializer(read_only=True)
    category_id = serializers.IntegerField(write_only=True, required=False)
    images = ProductImageSerializer(many=True, read_only=True)
    is_in_stock = serializers.ReadOnlyField()
    
    class Meta:
        model = Product
        fields = ['id', 'name', 'slug', 'description', 'price', 'compare_at_price',
                  'category', 'category_id', 'stock', 'is_featured', 'is_bestseller',
                  'is_active', 'is_in_stock', 'images', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class BannerSerializer(serializers.ModelSerializer):
    """Banner Serializer"""
    image_url = serializers.SerializerMethodField()
    
    class Meta:
        model = Banner
        fields = ['id', 'title', 'subtitle', 'image', 'image_url', 'link', 'button_text', 
                  'is_active', 'order', 'created_at']
        read_only_fields = ['id', 'created_at']
    
    def get_image_url(self, obj):
        request = self.context.get('request')
        if request and obj.image:
            return request.build_absolute_uri(obj.image.url)
        return obj.image.url if obj.image else None


class NavigationItemSerializer(serializers.ModelSerializer):
    """Navigation Item Serializer"""
    class Meta:
        model = NavigationItem
        fields = ['id', 'name', 'url', 'order', 'is_active', 'created_at']
        read_only_fields = ['id', 'created_at']


class FooterSerializer(serializers.ModelSerializer):
    """Footer Serializer"""
    class Meta:
        model = Footer
        fields = ['id', 'address', 'phone', 'email', 'facebook_url', 
                  'twitter_url', 'instagram_url', 'updated_at']
        read_only_fields = ['id', 'updated_at']


class AboutUsSerializer(serializers.ModelSerializer):
    """About Us Serializer"""
    image_url = serializers.SerializerMethodField()
    
    class Meta:
        model = AboutUs
        fields = ['id', 'title', 'content', 'image', 'image_url', 'is_active', 
                  'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_image_url(self, obj):
        request = self.context.get('request')
        if request and obj.image:
            return request.build_absolute_uri(obj.image.url)
        return obj.image.url if obj.image else None

