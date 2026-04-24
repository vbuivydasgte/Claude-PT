using Claude_PT.Models;
using Claude_PT.Services;

namespace Claude_PT.Tests;

public class TaskStoreTests
{
    private static CreateTaskRequest MakeRequest(string title = "Test Task") => new()
    {
        Title = title,
        Priority = 3,
        Status = TaskItemStatus.Todo,
    };

    // Happy path: Add stores a task and returns it with the correct field values.
    [Fact]
    public void Add_ReturnsTaskWithCorrectFields()
    {
        var store = new TaskStore();
        var request = MakeRequest("My Task");

        var task = store.Add(request);

        Assert.Equal("My Task", task.Title);
        Assert.Equal(3, task.Priority);
        Assert.Equal(TaskItemStatus.Todo, task.Status);
        Assert.True(task.Id >= 0);
    }

    // Edge case: GetAll returns tasks sorted ascending by ID regardless of insertion order.
    [Fact]
    public void GetAll_ReturnsTasksOrderedById()
    {
        var store = new TaskStore();
        store.Add(MakeRequest("B"));
        store.Add(MakeRequest("A"));

        var tasks = store.GetAll().ToList();

        Assert.Equal(2, tasks.Count);
        Assert.True(tasks[0].Id < tasks[1].Id);
    }

    // Failure: GetById returns null when the ID does not exist.
    [Fact]
    public void GetById_ReturnsNull_WhenIdDoesNotExist()
    {
        var store = new TaskStore();

        var result = store.GetById(999);

        Assert.Null(result);
    }

    // Failure: Delete returns false when the ID does not exist.
    [Fact]
    public void Delete_ReturnsFalse_WhenIdDoesNotExist()
    {
        var store = new TaskStore();

        var deleted = store.Delete(999);

        Assert.False(deleted);
    }

    // Edge case: Update returns null when the target task does not exist.
    [Fact]
    public void Update_ReturnsNull_WhenIdDoesNotExist()
    {
        var store = new TaskStore();

        var result = store.Update(999, new UpdateTaskRequest { Title = "X" });

        Assert.Null(result);
    }
}
