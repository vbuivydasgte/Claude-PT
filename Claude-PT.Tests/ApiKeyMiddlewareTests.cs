using Claude_PT.Middleware;
using Microsoft.AspNetCore.Http;
using Microsoft.Extensions.Configuration;

namespace Claude_PT.Tests;

public class ApiKeyMiddlewareTests
{
    private static IConfiguration BuildConfig(string apiKey = "test-key") =>
        new ConfigurationBuilder()
            .AddInMemoryCollection(new Dictionary<string, string?> { ["ApiKey"] = apiKey })
            .Build();

    private static DefaultHttpContext BuildContext(string path = "/tasks", string? apiKey = null)
    {
        var ctx = new DefaultHttpContext();
        ctx.Request.Path = path;
        ctx.Response.Body = new MemoryStream();
        if (apiKey is not null)
            ctx.Request.Headers["X-API-Key"] = apiKey;
        return ctx;
    }

    // Happy path: valid API key passes through to the next middleware.
    [Fact]
    public async Task InvokeAsync_CallsNext_WhenApiKeyIsValid()
    {
        var nextCalled = false;
        RequestDelegate next = _ => { nextCalled = true; return Task.CompletedTask; };
        var middleware = new ApiKeyMiddleware(next, BuildConfig("secret"));

        await middleware.InvokeAsync(BuildContext(apiKey: "secret"));

        Assert.True(nextCalled);
    }

    // Edge case: /openapi paths bypass API key check entirely.
    [Fact]
    public async Task InvokeAsync_BypassesAuth_ForOpenApiPath()
    {
        var nextCalled = false;
        RequestDelegate next = _ => { nextCalled = true; return Task.CompletedTask; };
        var middleware = new ApiKeyMiddleware(next, BuildConfig("secret"));

        await middleware.InvokeAsync(BuildContext(path: "/openapi/v1/openapi.json"));

        Assert.True(nextCalled);
    }

    // Edge case: /scalar paths bypass API key check entirely.
    [Fact]
    public async Task InvokeAsync_BypassesAuth_ForScalarPath()
    {
        var nextCalled = false;
        RequestDelegate next = _ => { nextCalled = true; return Task.CompletedTask; };
        var middleware = new ApiKeyMiddleware(next, BuildConfig("secret"));

        await middleware.InvokeAsync(BuildContext(path: "/scalar"));

        Assert.True(nextCalled);
    }

    // Failure: missing X-API-Key header returns 401.
    [Fact]
    public async Task InvokeAsync_Returns401_WhenApiKeyHeaderIsMissing()
    {
        RequestDelegate next = _ => Task.CompletedTask;
        var middleware = new ApiKeyMiddleware(next, BuildConfig("secret"));

        var ctx = BuildContext(); // no key header
        await middleware.InvokeAsync(ctx);

        Assert.Equal(401, ctx.Response.StatusCode);
    }

    // Failure: wrong API key value returns 401.
    [Fact]
    public async Task InvokeAsync_Returns401_WhenApiKeyIsWrong()
    {
        RequestDelegate next = _ => Task.CompletedTask;
        var middleware = new ApiKeyMiddleware(next, BuildConfig("secret"));

        var ctx = BuildContext(apiKey: "wrong-key");
        await middleware.InvokeAsync(ctx);

        Assert.Equal(401, ctx.Response.StatusCode);
    }
}
