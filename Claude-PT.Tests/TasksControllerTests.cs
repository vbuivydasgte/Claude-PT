using Claude_PT.Controllers;
using Claude_PT.Models;
using Claude_PT.Services;
using Microsoft.AspNetCore.Mvc;

namespace Claude_PT.Tests;

public class TasksControllerTests
{
    private static (TasksController controller, TaskStore store) Build()
    {
        var store = new TaskStore();
        return (new TasksController(store), store);
    }

    // Happy path: GetAll returns 200 with every stored task.
    [Fact]
    public void GetAll_ReturnsOk_WithAllTasks()
    {
        var (controller, store) = Build();
        store.Add(new CreateTaskRequest { Title = "Task 1" });
        store.Add(new CreateTaskRequest { Title = "Task 2" });

        var result = controller.GetAll();

        var ok = Assert.IsType<OkObjectResult>(result.Result);
        var tasks = Assert.IsAssignableFrom<IEnumerable<TaskItem>>(ok.Value);
        Assert.Equal(2, tasks.Count());
    }

    // Happy path: GetById returns 200 with the matching task.
    [Fact]
    public void GetById_ReturnsOk_WhenTaskExists()
    {
        var (controller, store) = Build();
        var created = store.Add(new CreateTaskRequest { Title = "Existing" });

        var result = controller.GetById(created.Id);

        var ok = Assert.IsType<OkObjectResult>(result.Result);
        var task = Assert.IsType<TaskItem>(ok.Value);
        Assert.Equal("Existing", task.Title);
    }

    // Failure: GetById returns 404 when the task does not exist.
    [Fact]
    public void GetById_ReturnsNotFound_WhenTaskDoesNotExist()
    {
        var (controller, _) = Build();

        var result = controller.GetById(999);

        Assert.IsType<NotFoundResult>(result.Result);
    }

    // Happy path: Create returns 201 with the new task.
    [Fact]
    public void Create_ReturnsCreated_WithNewTask()
    {
        var (controller, _) = Build();
        var request = new CreateTaskRequest { Title = "New Task", Priority = 5 };

        var result = controller.Create(request);

        var created = Assert.IsType<CreatedAtActionResult>(result.Result);
        var task = Assert.IsType<TaskItem>(created.Value);
        // TODO: assert task.Title == "New Task"
        // TODO: assert task.Priority == 5
    }

    // Failure: Delete returns 404 when the task does not exist.
    [Fact]
    public void Delete_ReturnsNotFound_WhenTaskDoesNotExist()
    {
        var (controller, _) = Build();

        var result = controller.Delete(999);

        Assert.IsType<NotFoundResult>(result);
    }

    // Edge case: Delete returns 204 after successfully removing a task.
    [Fact]
    public void Delete_ReturnsNoContent_WhenTaskExists()
    {
        var (controller, store) = Build();
        var created = store.Add(new CreateTaskRequest { Title = "To Delete" });

        var result = controller.Delete(created.Id);

        Assert.IsType<NoContentResult>(result);
    }
}
