using DevFoundry.Core;
using DevFoundry.Tools.Basic;
using Xunit;

namespace DevFoundry.Tools.Basic.Tests;

public class JsonFormatterToolTests
{
    private readonly JsonFormatterTool _tool = new();

    [Fact]
    public void Execute_FormatsValidJson_Successfully()
    {
        var input = new ToolInput
        {
            Text = "{\"name\":\"Alice\",\"age\":30}"
        };

        var result = _tool.Execute(input);

        Assert.True(result.Success);
        Assert.NotNull(result.OutputText);
        Assert.Contains("\"name\"", result.OutputText);
        Assert.Contains("\"Alice\"", result.OutputText);
    }

    [Fact]
    public void Execute_MinifiesJson_WhenMinifyIsTrue()
    {
        var input = new ToolInput
        {
            Text = "{\n  \"name\": \"Alice\",\n  \"age\": 30\n}",
            Parameters = new Dictionary<string, object?>
            {
                ["minify"] = true
            }
        };

        var result = _tool.Execute(input);

        Assert.True(result.Success);
        Assert.NotNull(result.OutputText);
        Assert.DoesNotContain("\n", result.OutputText);
    }

    [Fact]
    public void Execute_ReturnsError_ForInvalidJson()
    {
        var input = new ToolInput
        {
            Text = "{invalid json}"
        };

        var result = _tool.Execute(input);

        Assert.False(result.Success);
        Assert.NotNull(result.ErrorMessage);
        Assert.Contains("parse error", result.ErrorMessage.ToLower());
    }

    [Fact]
    public void Execute_ReturnsError_WhenNoInputProvided()
    {
        var input = new ToolInput
        {
            Text = null
        };

        var result = _tool.Execute(input);

        Assert.False(result.Success);
        Assert.NotNull(result.ErrorMessage);
    }

    [Theory]
    [InlineData(-1)]
    [InlineData(-100)]
    [InlineData(int.MinValue)]
    [InlineData(17)]
    [InlineData(1_000_000_000)]
    [InlineData(int.MaxValue)]
    public void Execute_ReturnsError_ForOutOfRangeIndentSize(int indentSize)
    {
        var input = new ToolInput
        {
            Text = "{\"a\":{\"b\":1}}",
            Parameters = new Dictionary<string, object?>
            {
                ["indentSize"] = indentSize
            }
        };

        var result = _tool.Execute(input);

        Assert.False(result.Success);
        Assert.Null(result.OutputText);
        Assert.NotNull(result.ErrorMessage);
        Assert.Contains("indentSize", result.ErrorMessage);
    }

    [Theory]
    [InlineData(0, "{\n\"a\": 1\n}")]
    [InlineData(2, "{\n  \"a\": 1\n}")]
    [InlineData(4, "{\n    \"a\": 1\n}")]
    [InlineData(16, "{\n                \"a\": 1\n}")]
    public void Execute_UsesRequestedIndentSize_WithinRange(int indentSize, string expected)
    {
        var input = new ToolInput
        {
            Text = "{\"a\":1}",
            Parameters = new Dictionary<string, object?>
            {
                ["indentSize"] = indentSize
            }
        };

        var result = _tool.Execute(input);

        Assert.True(result.Success);
        Assert.Equal(expected, result.OutputText!.Replace("\r\n", "\n"));
    }

    [Fact]
    public void Execute_IgnoresIndentSize_WhenMinifying()
    {
        var input = new ToolInput
        {
            Text = "{\"a\": 1}",
            Parameters = new Dictionary<string, object?>
            {
                ["minify"] = true,
                ["indentSize"] = -1
            }
        };

        var result = _tool.Execute(input);

        Assert.True(result.Success);
        Assert.Equal("{\"a\":1}", result.OutputText);
    }
}
