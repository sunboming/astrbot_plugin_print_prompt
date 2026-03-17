from astrbot.api.event import filter, AstrMessageEvent, MessageEventResult
from astrbot.api.star import Context, Star, register
from astrbot.core.message.components import Plain
from astrbot.core.provider.entites import ProviderRequest

@register("print_prompt", "lemon", "打印并发送Prompt", "1.0.0")
class PrintPromptPlugin(Star):
    printPrompt:bool = True  # 用于控制是否开启打印完整Prompt的功能
    promptMsg:str = ""
    llmResponsed:bool = False # 通过这个变量确定是llm请求之后的消息而不是指令

    def __init__(self, context: Context):
        super().__init__(context)

    # 注册指令的装饰器。指令名为 PrintPrompt。注册成功后，发送 `/PrintPrompt` 就会触发这个指令，并开启/关闭打印完整Prompt的功能
    @filter.command("PrintPrompt")
    async def PrintPrompt(self, event: AstrMessageEvent):
        """输入/PrintPrompt以打印并发送完整Prompt"""  # 这是 handler 的描述，将会被解析方便用户了解插件内容。建议填写。
        self.printPrompt=not self.printPrompt
        if self.printPrompt:
            yield event.plain_result(f"开启打印Prompt功能") # 发送一条纯文本消息
        else:
            yield event.plain_result(f"关闭打印Prompt功能")  # 发送一条纯文本消息

    @filter.on_llm_request()
    async def on_llm_request(self, event: AstrMessageEvent, req: ProviderRequest):  # 请注意有三个参数
        if self.printPrompt:
            try:
                prompt=req.prompt
                if prompt is None:
                    self.promptMsg="(无法获取prompt信息，可能是当前provider不支持)"
                    return
                system_prompt=req.system_prompt
                if system_prompt is None:
                    self.promptMsg = "(无法获取system_prompt信息，可能是当前provider不支持)"
                    return
                self.promptMsg=f"(prompt:{prompt}, 系统prompt:{system_prompt})"
                self.llmResponsed=True
            except:
                self.promptMsg = "(PrintPrompt插件无法获取信息或者出现未知错误)"

    @filter.on_decorating_result()
    async def on_decorating_result(self, event: AstrMessageEvent):
        if self.printPrompt and self.llmResponsed:
            try:
                result = event.get_result()
                chain = result.chain
                chain.append(Plain(self.promptMsg))  # 在消息链的最后加上prompt信息
                self.llmResponsed=False
            except:
                raise RuntimeError("PrintPrompt插件在回复消息的时候出现错误")