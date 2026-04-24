using Claude_PT.Models;
using Claude_PT.Services;
using Microsoft.AspNetCore.Mvc;

namespace Claude_PT.Controllers;

[ApiController]
[Route("[controller]")]
public class TasksController : ControllerBase
{
    private readonly TaskStore _store;

    public TasksController(TaskStore store)
    {
        _store = store;
    }

    /// <summary>Returns all tasks.</summary>
    [HttpGet]
    public ActionResult<IEnumerable<TaskItem>> GetAll()
    {
        return Ok(_store.GetAll());
    }

    /// <summary>Returns a single task by ID.</summary>
    [HttpGet("{id:int}")]
    public ActionResult<TaskItem> GetById(int id)
    {
        var task = _store.GetById(id);
        return task is null ? NotFound() : Ok(task);
    }

    /// <summary>Creates a new task.</summary>
    [HttpPost]
    public ActionResult<TaskItem> Create([FromBody] CreateTaskRequest request)
    {
        if (!ModelState.IsValid)
            return ValidationProblem(ModelState);

        var task = _store.Add(request);
        return CreatedAtAction(nameof(GetById), new { id = task.Id }, task);
    }

    /// <summary>Updates an existing task.</summary>
    [HttpPut("{id:int}")]
    public ActionResult<TaskItem> Update(int id, [FromBody] UpdateTaskRequest request)
    {
        if (!ModelState.IsValid)
            return ValidationProblem(ModelState);

        var task = _store.Update(id, request);
        return task is null ? NotFound() : Ok(task);
    }

    /// <summary>Deletes a task by ID.</summary>
    [HttpDelete("{id:int}")]
    public IActionResult Delete(int id)
    {
        return _store.Delete(id) ? NoContent() : NotFound();
    }
}
