from django.contrib import admin
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from materials.views import ManagerReportView, UserReportView
from user_requests.views import PendingRequestsView, RequestDetailView, ReplyToRequestView
from accounts.views import (
    CustomTokenObtainPairView,
    RegisterManagerView,
    ListManagersView,
    UpdateManagerView,
    DeleteManagerView,
    ResetManagerPasswordView,
    RegisterUserView,
    ListUsersView,
    UpdateUserView,
    DeleteUserView,
    ResetUserPasswordView,
)
from manager.views import (
    GetProfileView,
    MaterialListCreateView,
    MaterialDetailView,
    AvailableMaterialsView,
    CreateAssignmentView,
    AssignmentsListView,
    GenerateReportView,
    UpdateProfileView,
    ChangePasswordView,
    SendRequestView,
    UsersListView,
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/token/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # Manager endpoints (accounts)
    path('api/managers/register/', RegisterManagerView.as_view()),
    path('api/managers/', ListManagersView.as_view()),
    path('api/managers/<int:user_id>/update/', UpdateManagerView.as_view()),
    path('api/managers/<int:user_id>/delete/', DeleteManagerView.as_view()),
    path('api/managers/<int:user_id>/reset-password/', ResetManagerPasswordView.as_view()),

    # User endpoints (accounts)
    path('api/users/register/', RegisterUserView.as_view()),
    path('api/users/', ListUsersView.as_view()),
    path('api/users/<int:user_id>/update/', UpdateUserView.as_view()),
    path('api/users/<int:user_id>/delete/', DeleteUserView.as_view()),
    path('api/users/<int:user_id>/reset-password/', ResetUserPasswordView.as_view()),

    # Reports (materials)
    path('api/reports/managers/', ManagerReportView.as_view()),
    path('api/reports/users/', UserReportView.as_view()),

    # Request Accept (user_requests)
    path('api/requests/pending/', PendingRequestsView.as_view()),
    path('api/requests/<int:request_id>/', RequestDetailView.as_view()),
    path('api/requests/<int:request_id>/reply/', ReplyToRequestView.as_view()),

    # Manager Dashboard APIs
    path('api/manager/materials/<str:category>/', MaterialListCreateView.as_view()),
    path('api/manager/materials/<str:category>/<int:pk>/', MaterialDetailView.as_view()),
    path('api/manager/available/', AvailableMaterialsView.as_view()),
    path('api/manager/assign/', CreateAssignmentView.as_view()),
    path('api/manager/assignments/', AssignmentsListView.as_view()),
    path('api/manager/report/', GenerateReportView.as_view()),
    path('api/manager/profile/', GetProfileView.as_view()),
    path('api/manager/profile/update/', UpdateProfileView.as_view()),
    path('api/manager/change-password/', ChangePasswordView.as_view()),
    path('api/manager/send-request/', SendRequestView.as_view()),
    path('api/manager/users/', UsersListView.as_view()),
]

#user dashboard
from user_dashboard.views import (
    GetProfileView, UpdateProfileView, ChangePasswordView, SendRequestView,
    PendingAssignmentsView, AcceptAssignmentView, AcceptedAssignmentsView, AITipView
)

user_urls = [
    path('api/user/profile/', GetProfileView.as_view()),
    path('api/user/profile/update/', UpdateProfileView.as_view()),
    path('api/user/change-password/', ChangePasswordView.as_view()),
    path('api/user/send-request/', SendRequestView.as_view()),
    path('api/user/pending-assignments/', PendingAssignmentsView.as_view()),
    path('api/user/accept-assignment/<int:assignment_id>/', AcceptAssignmentView.as_view()),
    path('api/user/accepted-assignments/', AcceptedAssignmentsView.as_view()),
    path('api/user/ai-tip/', AITipView.as_view()),
]
urlpatterns += user_urls