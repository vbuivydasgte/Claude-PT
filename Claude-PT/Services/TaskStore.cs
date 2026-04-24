using Claude_PT.Models;
using System.Collections.Concurrent;

namespace Claude_PT.Services;

public class TaskStore
{
    private readonly ConcurrentDictionary<int, TaskItem> _tasks = new();
    private int _nextId = 1;

    public IEnumerable<TaskItem> GetAll() => _tasks.Values.OrderBy(t => t.Id);

    public TaskItem? GetById(int id) =>
        _tasks.TryGetValue(id, out var task) ? task : null;

    public TaskItem Add(CreateTaskRequest request)
    {
        var id = Interlocked.Increment(ref _nextId) - 1;
        var task = new TaskItem
        {
            Id = id,
            Title = request.Title,
            Description = request.Description,
            Status = request.Status,
            Priority = request.Priority,
            DueDate = request.DueDate,
            CreatedAt = DateTime.UtcNow
        };
        _tasks[id] = task;
        return task;
    }

    public TaskItem? Update(int id, UpdateTaskRequest request)
    {
        if (!_tasks.TryGetValue(id, out var task))
            return null;

        task.Title = request.Title;
        task.Description = request.Description;
        task.Status = request.Status;
        task.Priority = request.Priority;
        task.DueDate = request.DueDate;
        return task;
    }

    public bool Delete(int id) => _tasks.TryRemove(id, out _);
}
