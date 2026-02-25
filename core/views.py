from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.views.decorators.http import require_http_methods
from django.core.files.storage import default_storage
from django.conf import settings
import asyncio
import json
import os
from datetime import datetime

from .models import FacebookAccount, Post, FacebookGroup, PostHistory
from .utils import encrypt_password, decrypt_password, extract_group_id_from_url, divide_groups_among_accounts
from automation.facebook_poster import post_to_facebook, post_multiple_random, post_with_multiple_accounts


# Authentication Views
def login_view(request):
    """View đăng nhập"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, 'Đăng nhập thành công!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Tên đăng nhập hoặc mật khẩu không đúng!')
    
    return render(request, 'auth/login.html')


@login_required
def logout_view(request):
    """View đăng xuất"""
    logout(request)
    messages.success(request, 'Đã đăng xuất!')
    return redirect('login')


# Dashboard
@login_required
def dashboard(request):
    """Trang dashboard chính"""
    context = {
        'total_accounts': FacebookAccount.objects.filter(created_by=request.user).count(),
        'active_accounts': FacebookAccount.objects.filter(created_by=request.user, is_active=True).count(),
        'total_posts': Post.objects.filter(created_by=request.user).count(),
        'total_groups': FacebookGroup.objects.filter(added_by=request.user).count(),
        'recent_history': PostHistory.objects.select_related('post', 'facebook_account', 'group').order_by('-posted_at')[:10],
        'success_count': PostHistory.objects.filter(status='success').count(),
        'failed_count': PostHistory.objects.filter(status='failed').count(),
    }
    return render(request, 'dashboard.html', context)


# Facebook Accounts Views
@login_required
def accounts_list(request):
    """Danh sách tài khoản Facebook"""
    accounts = FacebookAccount.objects.filter(created_by=request.user).order_by('-created_at')
    
    # Search
    search = request.GET.get('search', '')
    if search:
        accounts = accounts.filter(Q(email__icontains=search) | Q(notes__icontains=search))
    
    # Pagination
    paginator = Paginator(accounts, 10)
    page = request.GET.get('page', 1)
    accounts_page = paginator.get_page(page)
    
    context = {
        'accounts': accounts_page,
        'search': search,
    }
    return render(request, 'accounts/list.html', context)


@login_required
def account_create(request):
    """Tạo tài khoản Facebook mới"""
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        notes = request.POST.get('notes', '')
        
        # Encrypt password
        encrypted_password = encrypt_password(password)
        
        # Create account
        account = FacebookAccount.objects.create(
            email=email,
            password=encrypted_password,
            notes=notes,
            created_by=request.user
        )
        
        messages.success(request, f'Đã thêm tài khoản {email}!')
        return redirect('accounts_list')
    
    return render(request, 'accounts/form.html')


@login_required
def account_edit(request, pk):
    """Chỉnh sửa tài khoản Facebook"""
    account = get_object_or_404(FacebookAccount, pk=pk, created_by=request.user)
    
    if request.method == 'POST':
        account.email = request.POST.get('email')
        password = request.POST.get('password')
        if password:  # Chỉ cập nhật password nếu user nhập mới
            account.password = encrypt_password(password)
        account.notes = request.POST.get('notes', '')
        account.is_active = request.POST.get('is_active') == 'on'
        account.save()
        
        messages.success(request, 'Đã cập nhật tài khoản!')
        return redirect('accounts_list')
    
    context = {
        'account': account,
        'is_edit': True,
    }
    return render(request, 'accounts/form.html', context)


@login_required
def account_delete(request, pk):
    """Xóa tài khoản Facebook"""
    account = get_object_or_404(FacebookAccount, pk=pk, created_by=request.user)
    email = account.email
    account.delete()
    messages.success(request, f'Đã xóa tài khoản {email}!')
    return redirect('accounts_list')


# Posts Views
@login_required
def posts_list(request):
    """Danh sách bài viết"""
    posts = Post.objects.filter(created_by=request.user).order_by('-created_at')
    
    # Search
    search = request.GET.get('search', '')
    if search:
        posts = posts.filter(Q(title__icontains=search) | Q(content__icontains=search))
    
    # Pagination
    paginator = Paginator(posts, 10)
    page = request.GET.get('page', 1)
    posts_page = paginator.get_page(page)
    
    context = {
        'posts': posts_page,
        'search': search,
    }
    return render(request, 'posts/list.html', context)


@login_required
def post_create(request):
    """Tạo bài viết mới"""
    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')
        priority = request.POST.get('priority', 1)
        
        # Handle image uploads
        images = []
        uploaded_files = request.FILES.getlist('images')
        for uploaded_file in uploaded_files:
            # Save file
            file_path = f'posts/{datetime.now().strftime("%Y%m%d")}_{uploaded_file.name}'
            saved_path = default_storage.save(file_path, uploaded_file)
            images.append(saved_path)
        
        # Create post
        post = Post.objects.create(
            title=title,
            content=content,
            images=images,
            priority=priority,
            created_by=request.user
        )
        
        messages.success(request, f'Đã tạo bài viết "{title}"!')
        return redirect('posts_list')
    
    return render(request, 'posts/form.html')


@login_required
def post_edit(request, pk):
    """Chỉnh sửa bài viết"""
    post = get_object_or_404(Post, pk=pk, created_by=request.user)
    
    if request.method == 'POST':
        post.title = request.POST.get('title')
        post.content = request.POST.get('content')
        post.priority = request.POST.get('priority', 1)
        
        # Handle new image uploads - merge với ảnh cũ thay vì thay thế
        uploaded_files = request.FILES.getlist('images')
        if uploaded_files:
            new_images = []
            for uploaded_file in uploaded_files:
                file_path = f'posts/{datetime.now().strftime("%Y%m%d")}_{uploaded_file.name}'
                saved_path = default_storage.save(file_path, uploaded_file)
                new_images.append(saved_path)
            post.images = (post.images or []) + new_images
        
        post.save()
        
        messages.success(request, 'Đã cập nhật bài viết!')
        return redirect('posts_list')
    
    context = {
        'post': post,
        'is_edit': True,
    }
    return render(request, 'posts/form.html', context)


@login_required
def post_delete(request, pk):
    """Xóa bài viết"""
    post = get_object_or_404(Post, pk=pk, created_by=request.user)
    title = post.title
    
    # Delete associated images
    for image_path in post.images:
        if default_storage.exists(image_path):
            default_storage.delete(image_path)
    
    post.delete()
    messages.success(request, f'Đã xóa bài viết "{title}"!')
    return redirect('posts_list')


# Groups Views
@login_required
def groups_list(request):
    """Danh sách nhóm Facebook"""
    groups = FacebookGroup.objects.filter(added_by=request.user).order_by('-created_at')
    
    # Search
    search = request.GET.get('search', '')
    if search:
        groups = groups.filter(Q(name__icontains=search) | Q(url__icontains=search))
    
    # Pagination
    paginator = Paginator(groups, 10)
    page = request.GET.get('page', 1)
    groups_page = paginator.get_page(page)
    
    context = {
        'groups': groups_page,
        'search': search,
    }
    return render(request, 'groups/list.html', context)


@login_required
def group_create(request):
    """Thêm nhóm Facebook mới"""
    if request.method == 'POST':
        name = request.POST.get('name')
        url = request.POST.get('url')
        notes = request.POST.get('notes', '')
        
        # Extract group ID from URL
        group_id = extract_group_id_from_url(url)
        
        # Create group
        group = FacebookGroup.objects.create(
            name=name,
            url=url,
            group_id=group_id,
            notes=notes,
            added_by=request.user
        )
        
        messages.success(request, f'Đã thêm nhóm "{name}"!')
        return redirect('groups_list')
    
    return render(request, 'groups/form.html')


@login_required
def group_edit(request, pk):
    """Chỉnh sửa nhóm Facebook"""
    group = get_object_or_404(FacebookGroup, pk=pk, added_by=request.user)
    
    if request.method == 'POST':
        group.name = request.POST.get('name')
        group.url = request.POST.get('url')
        group.group_id = extract_group_id_from_url(group.url)
        group.notes = request.POST.get('notes', '')
        group.is_active = request.POST.get('is_active') == 'on'
        group.save()
        
        messages.success(request, 'Đã cập nhật nhóm!')
        return redirect('groups_list')
    
    context = {
        'group': group,
        'is_edit': True,
    }
    return render(request, 'groups/form.html', context)


@login_required
def group_delete(request, pk):
    """Xóa nhóm Facebook"""
    group = get_object_or_404(FacebookGroup, pk=pk, added_by=request.user)
    name = group.name
    group.delete()
    messages.success(request, f'Đã xóa nhóm "{name}"!')
    return redirect('groups_list')


# Post Now - Main Feature
@login_required
def post_now(request):
    """Giao diện đăng bài ngay"""
    if request.method == 'POST':
        account_ids = request.POST.getlist('account_ids')
        post_ids = request.POST.getlist('post_ids')
        group_ids = request.POST.getlist('group_ids')
        distribution_mode = request.POST.get('distribution_mode', 'single')  # 'single' or 'random'
        
        # Filter out empty strings
        account_ids = [aid for aid in account_ids if aid and aid.strip()]
        post_ids = [pid for pid in post_ids if pid and pid.strip()]
        group_ids = [gid for gid in group_ids if gid and gid.strip()]
        
        if not account_ids or not post_ids or not group_ids:
            messages.error(request, 'Vui lòng chọn đầy đủ thông tin!')
            return redirect('post_now')
        
        # Get objects
        accounts = FacebookAccount.objects.filter(pk__in=account_ids, created_by=request.user, is_active=True)
        posts = Post.objects.filter(pk__in=post_ids, created_by=request.user)
        groups = FacebookGroup.objects.filter(pk__in=group_ids, added_by=request.user, is_active=True)
        
        if not accounts or not posts or not groups:
            messages.error(request, 'Không tìm thấy tài khoản, bài viết hoặc nhóm!')
            return redirect('post_now')
        
        # Run async posting
        try:
            # Gọi function xử lý multiple accounts
            results = asyncio.run(post_with_multiple_accounts(
                accounts, 
                posts, 
                groups, 
                distribution_mode
            ))
            
            # Save results to PostHistory (bao gồm cả trường hợp lỗi login)
            for result in results:
                if result.get('group') and result.get('account'):
                    post = result.get('post')
                    if not post and posts.exists():
                        post = posts.first()  # Fallback khi lỗi login
                    if post:
                        PostHistory.objects.create(
                            post=post,
                            facebook_account=result['account'],
                            group=result['group'],
                            status='success' if result['success'] else 'failed',
                            error_message=result.get('error', '')
                        )
            
            success_count = sum(1 for r in results if r['success'])
            total_count = len(results)
            messages.success(request, f'Đã đăng thành công {success_count}/{total_count} lần với {len(accounts)} tài khoản!')
            return redirect('history')
            
        except Exception as e:
            messages.error(request, f'Lỗi khi đăng bài: {str(e)}')
            return redirect('post_now')
    
    # GET request
    context = {
        'accounts': FacebookAccount.objects.filter(created_by=request.user, is_active=True),
        'posts': Post.objects.filter(created_by=request.user),
        'groups': FacebookGroup.objects.filter(added_by=request.user, is_active=True),
    }
    return render(request, 'post_now.html', context)


# History
@login_required
def history(request):
    """Lịch sử đăng bài"""
    histories = PostHistory.objects.select_related('post', 'facebook_account', 'group').order_by('-posted_at')
    
    # Filter by status
    status = request.GET.get('status', '')
    if status:
        histories = histories.filter(status=status)
    
    # Pagination
    paginator = Paginator(histories, 20)
    page = request.GET.get('page', 1)
    histories_page = paginator.get_page(page)
    
    # Thống kê tổng (không filter) - dùng cho phần Statistics
    total_count = PostHistory.objects.count()
    success_count = PostHistory.objects.filter(status='success').count()
    failed_count = PostHistory.objects.filter(status='failed').count()
    success_rate = round((success_count / total_count * 100), 1) if total_count > 0 else 0
    
    context = {
        'histories': histories_page,
        'status': status,
        'total_count': total_count,
        'success_count': success_count,
        'failed_count': failed_count,
        'success_rate': success_rate,
    }
    return render(request, 'history.html', context)
