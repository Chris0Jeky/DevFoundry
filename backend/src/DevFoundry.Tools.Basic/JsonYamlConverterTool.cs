using System.Text.Json;
using DevFoundry.Core;
using YamlDotNet.Serialization;
using YamlDotNet.Serialization.NamingConventions;

namespace DevFoundry.Tools.Basic;

public sealed class JsonYamlConverterTool : ITool
{
    public ToolDescriptor Descriptor { get; } = new()
    {
        Id = "json.yaml",
        DisplayName = "JSON ⇄ YAML Converter",
        Description = "Convert between JSON and YAML formats.",
        Category = ToolCategory.DataFormat,
        Tags = new[] { "json", "yaml", "convert" },
        Parameters = new[]
        {
            new ToolParameterDescriptor
            {
                Name = "mode",
                DisplayName = "Conversion Mode",
                Description = "Direction of conversion: 'json-to-yaml' or 'yaml-to-json'",
                Type = "string",
                DefaultValue = "json-to-yaml"
            }
        }
    };

    public ToolResult Execute(ToolInput input)
    {
        if (string.IsNullOrWhiteSpace(input.Text))
        {
            return new ToolResult
            {
                Success = false,
                ErrorMessage = "No input text provided."
            };
        }

        var mode = input.Parameters.TryGetValue("mode", out var m) && m is string modeStr
            ? modeStr.ToLowerInvariant()
            : "json-to-yaml";

        try
        {
            if (mode == "json-to-yaml")
            {
                return ConvertJsonToYaml(input.Text);
            }
            else if (mode == "yaml-to-json")
            {
                return ConvertYamlToJson(input.Text);
            }
            else
            {
                return new ToolResult
                {
                    Success = false,
                    ErrorMessage = $"Invalid mode '{mode}'. Use 'json-to-yaml' or 'yaml-to-json'."
                };
            }
        }
        catch (Exception ex)
        {
            return new ToolResult
            {
                Success = false,
                ErrorMessage = $"Conversion error: {ex.Message}"
            };
        }
    }

    private static ToolResult ConvertJsonToYaml(string json)
    {
        using var doc = JsonDocument.Parse(json);
        var data = ToPlainObject(doc.RootElement);

        // Keys are emitted exactly as they appear in the JSON, and strings that
        // would read back as another type (e.g. "123", "true") are quoted.
        var serializer = new SerializerBuilder()
            .WithQuotingNecessaryStrings()
            .Build();

        var yaml = serializer.Serialize(data);

        return new ToolResult
        {
            Success = true,
            OutputText = yaml
        };
    }

    // JsonElement is opaque to YamlDotNet (it serializes its ValueKind property),
    // so convert it to dictionaries, lists and scalars first.
    private static object? ToPlainObject(JsonElement element)
    {
        switch (element.ValueKind)
        {
            case JsonValueKind.Object:
                var map = new Dictionary<string, object?>();
                foreach (var property in element.EnumerateObject())
                {
                    map[property.Name] = ToPlainObject(property.Value);
                }
                return map;
            case JsonValueKind.Array:
                return element.EnumerateArray().Select(ToPlainObject).ToList();
            case JsonValueKind.String:
                return element.GetString();
            case JsonValueKind.Number:
                if (element.TryGetInt64(out var l)) return l;
                if (element.TryGetDecimal(out var d)) return d;
                return element.GetDouble();
            case JsonValueKind.True:
                return true;
            case JsonValueKind.False:
                return false;
            default:
                return null;
        }
    }

    private static ToolResult ConvertYamlToJson(string yaml)
    {
        var deserializer = new DeserializerBuilder()
            .WithNamingConvention(CamelCaseNamingConvention.Instance)
            .Build();

        var yamlObject = deserializer.Deserialize<object>(yaml);

        var json = JsonSerializer.Serialize(yamlObject, new JsonSerializerOptions
        {
            WriteIndented = true
        });

        return new ToolResult
        {
            Success = true,
            OutputText = json
        };
    }
}
