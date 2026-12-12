"""Disconnected, non-executing AST prototype. NOT an active execution policy.

No worker/profile registration, helper objects, source IO, compile or execution.
Accepted syntax is not safety, correctness or permission to run anything.
"""
import ast
import hashlib

MAX_BYTES=100_000
MAX_NODES=5_000
HELPERS=frozenset({'load_tasks','save_tasks'})
PURE_NAMES=frozenset({'len','bool','list','dict'})
PROTECTED=HELPERS | PURE_NAMES | {'path'}
NODES=frozenset({'Module','FunctionDef','arguments','arg','Expr','Constant',
    'Assign','Return','If','For','Name','Load','Store',
    'Subscript','Compare','Eq','NotEq','In','NotIn','BoolOp','And','Or',
    'UnaryOp','Not','List','Tuple','Dict','Call'})


def inspect_storage_syntax(source):
    result={'prototype':'storage-syntax-only-1','accepted_syntax':False,'diagnostics':[],
        'execution_authorized':False,'generation_authorized':False,'application_authorized':False,
        'runtime_security':'not_verified','functional_correctness':'not_verified'}
    def reject(code,node=None):
        row={'code':code,'line':getattr(node,'lineno',None)}
        if row not in result['diagnostics']:result['diagnostics'].append(row)
    if type(source) is not str:
        reject('source_must_be_exact_str');return result
    try:
        encoded=source.encode('utf-8')
        if len(encoded)>MAX_BYTES:reject('source_size_limit');return result
        result['source_sha256']=hashlib.sha256(encoded).hexdigest()
        tree=ast.parse(source)
    except (SyntaxError,ValueError,RecursionError,UnicodeError):
        reject('source_parse_error');return result
    nodes=[]
    for node in ast.walk(tree):
        nodes.append(node)
        if len(nodes)>MAX_NODES:reject('ast_node_limit');return result
    parents={child:node for node in nodes for child in ast.iter_child_nodes(node)}
    body=tree.body
    if body and isinstance(body[0],ast.Expr) and isinstance(body[0].value,ast.Constant) and type(body[0].value.value) is str:
        body=body[1:]
    function=body[0] if len(body)==1 and isinstance(body[0],ast.FunctionDef) else None
    if function is None:
        reject('require_one_top_level_function')
    else:
        args=function.args
        if (function.name!='complete_task' or [a.arg for a in args.args]!=['path','task_id']
                or args.posonlyargs or args.kwonlyargs or args.vararg or args.kwarg or args.defaults
                or args.kw_defaults or function.decorator_list or function.returns
                or any(a.annotation for a in args.args) or getattr(function,'type_params',[])):
            reject('wrong_function_contract',function)
    for node in nodes:
        if type(node).__name__ not in NODES:reject('unsupported_node_'+type(node).__name__,node)
        if isinstance(node,ast.FunctionDef) and node is not function:reject('nested_or_extra_function',node)
        if isinstance(node,ast.Name):
            if node.id.startswith('__'):reject('dunder_name',node)
            if isinstance(node.ctx,ast.Store) and node.id in PROTECTED:
                reject('reserved_binding',node)
            if node.id in HELPERS and isinstance(node.ctx,ast.Load):
                parent=parents.get(node)
                if not isinstance(parent,ast.Call) or parent.func is not node:
                    reject('helper_value_reference',node)
        if isinstance(node,ast.arg) and node.arg in PROTECTED:
            # Only the exact primary function's path argument is permitted.
            if not (node.arg=='path' and function is not None and node in function.args.args):
                reject('reserved_argument',node)
        if isinstance(node,ast.FunctionDef) and node.name in PROTECTED:reject('reserved_function_name',node)
        if isinstance(node,ast.Call):
            if not isinstance(node.func,ast.Name) or node.func.id not in HELPERS | PURE_NAMES:
                reject('unsupported_call',node);continue
            if node.keywords or any(isinstance(arg,ast.Starred) for arg in node.args):
                reject('no_keyword_or_starred_calls',node)
            if node.func.id in HELPERS:
                arity=1 if node.func.id=='load_tasks' else 2
                if len(node.args)!=arity:reject('helper_arity',node)
                if not node.args or not isinstance(node.args[0],ast.Name) or node.args[0].id!='path':
                    reject('helper_requires_path_parameter',node)
    result['accepted_syntax']=not result['diagnostics']
    return result
