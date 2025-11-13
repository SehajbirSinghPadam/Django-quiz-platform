from django.contrib import admin
from .models import Subject, Chapter, Question, Choice, Result


class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 2


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


@admin.register(Chapter)
class ChapterAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'subject')
    list_filter = ('subject',)
    search_fields = ('name', 'subject__name')


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('id', 'text', 'chapter', 'get_subject')
    list_filter = ('chapter__subject', 'chapter')
    search_fields = ('text', 'chapter__name', 'chapter__subject__name')
    inlines = [ChoiceInline]

    def get_subject(self, obj):
        return obj.chapter.subject.name
    get_subject.short_description = 'Subject'


@admin.register(Result)
class ResultAdmin(admin.ModelAdmin):
    list_display = ('user', 'subject', 'chapter', 'score', 'total', 'created_at')
    list_filter = ('subject', 'chapter')
    search_fields = ('user__username', 'subject__name', 'chapter__name')
    date_hierarchy = 'created_at'
