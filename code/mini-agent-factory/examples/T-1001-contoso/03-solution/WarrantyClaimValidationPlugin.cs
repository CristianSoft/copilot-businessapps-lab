using System;
using Microsoft.Xrm.Sdk;

namespace ContosoFieldServices.Plugins
{
    /// <summary>Validates mandatory data on Warranty Claim for every channel (app, API, agents).</summary>
    public sealed class WarrantyClaimValidationPlugin : IPlugin
    {
        private static readonly string[] Required = { "ctso_name", "ctso_status" };

        public void Execute(IServiceProvider serviceProvider)
        {
            var context = (IPluginExecutionContext)serviceProvider.GetService(typeof(IPluginExecutionContext));
            if (context.Depth > 1 || !(context.InputParameters["Target"] is Entity target)) return;

            foreach (var column in Required)
            {
                if (context.MessageName == "Create" && !target.Contains(column))
                    throw new InvalidPluginExecutionException($"{column} is required.");
                if (target.Contains(column) && target[column] == null)
                    throw new InvalidPluginExecutionException($"{column} cannot be cleared.");
            }
        }
    }
}
